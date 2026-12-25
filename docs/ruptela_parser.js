/**
 * Ruptela AVL Protocol Parser
 * Supports Protocol v1.82+
 * 
 * Reference: Ruptela Protocol Documentation
 */

const EventEmitter = require('events');

// Ruptela IO Parameter definitions
const IO_DEFINITIONS = {
  // 1-byte parameters
  5: { name: 'ignition', description: 'Ignition Status', type: 'boolean' },
  29: { name: 'analog_input_1', description: 'Analog Input 1', unit: 'mV' },
  30: { name: 'analog_input_2', description: 'Analog Input 2', unit: 'mV' },
  65: { name: 'external_voltage', description: 'External Voltage', unit: 'V', multiplier: 0.001 },
  137: { name: 'movement', description: 'Movement Status', type: 'boolean' },
  
  // 2-byte parameters  
  20: { name: 'hdop', description: 'HDOP', multiplier: 0.1 },
  21: { name: 'external_voltage_2', description: 'External Voltage', unit: 'V', multiplier: 0.1 },
  22: { name: 'internal_battery', description: 'Internal Battery', unit: 'V', multiplier: 0.01 },
  23: { name: 'gsm_signal', description: 'GSM Signal Level', unit: 'dBm' },
  
  // 4-byte parameters
  402: { name: 'odometer', description: 'Total Odometer', unit: 'm' },
  403: { name: 'engine_hours', description: 'Engine Hours', unit: 'seconds' },
  
  // CAN/OBD Parameters
  100: { name: 'engine_rpm', description: 'Engine RPM', unit: 'rpm' },
  101: { name: 'fuel_level', description: 'Fuel Level', unit: '%' },
  116: { name: 'coolant_temp', description: 'Coolant Temperature', unit: '°C', offset: -40 },
  
  // Driver behavior
  652: { name: 'acceleration_x', description: 'Acceleration X', unit: 'mG' },
  653: { name: 'acceleration_y', description: 'Acceleration Y', unit: 'mG' },
  654: { name: 'acceleration_z', description: 'Acceleration Z', unit: 'mG' },
  
  // Advanced parameters (8-byte)
  876: { name: 'vin', description: 'Vehicle Identification Number', type: 'string' },
  926: { name: 'dtc_codes', description: 'Diagnostic Trouble Codes', type: 'array' },
};

// Command IDs
const COMMANDS = {
  RECORDS: 0x01,         // Standard records
  EXTENDED_RECORDS: 0x44, // Extended records (Codec 8 Extended equivalent)
  ACK: 0x64,             // Server acknowledgment
  SMS: 0x02,             // SMS command
  IDENTIFY: 0x03,        // Device identification
  CONFIG: 0x04,          // Configuration
  FIRMWARE: 0x05,        // Firmware update
};

class RuptelaParser extends EventEmitter {
  constructor(options = {}) {
    super();
    this.ioDefinitions = { ...IO_DEFINITIONS, ...options.customIO };
    this.debug = options.debug || false;
  }

  /**
   * Parse complete Ruptela packet
   * @param {Buffer} buffer - Raw packet buffer
   * @returns {Object} - Parsed data
   */
  parse(buffer) {
    try {
      let offset = 0;
      const result = {
        packetLength: 0,
        imei: '',
        commandId: 0,
        commandName: '',
        payload: null,
        crc: 0,
        isValid: false
      };

      // Packet length (2 bytes)
      result.packetLength = buffer.readUInt16BE(offset);
      offset += 2;

      // IMEI (8 bytes, stored as hex)
      const imeiBuffer = buffer.slice(offset, offset + 8);
      result.imei = this._parseIMEI(imeiBuffer);
      offset += 8;

      // Command ID (1 byte)
      result.commandId = buffer.readUInt8(offset);
      result.commandName = this._getCommandName(result.commandId);
      offset += 1;

      // Parse payload based on command type
      const payloadLength = result.packetLength - 8 - 1 - 2; // Exclude IMEI, command, CRC
      
      if (result.commandId === COMMANDS.RECORDS || result.commandId === COMMANDS.EXTENDED_RECORDS) {
        const isExtended = result.commandId === COMMANDS.EXTENDED_RECORDS;
        result.payload = this._parseRecordsPayload(buffer, offset, payloadLength, isExtended);
      } else {
        result.payload = { raw: buffer.slice(offset, offset + payloadLength).toString('hex') };
      }
      
      offset += payloadLength;

      // CRC16 (2 bytes)
      result.crc = buffer.readUInt16BE(offset);

      // Validate CRC
      const dataForCRC = buffer.slice(0, buffer.length - 2);
      const calculatedCRC = this._calculateCRC16(dataForCRC);
      result.crcValid = calculatedCRC === result.crc;
      result.isValid = result.crcValid;

      return result;

    } catch (error) {
      this.emit('error', error);
      return { isValid: false, error: error.message };
    }
  }

  /**
   * Parse IMEI from 8-byte buffer
   * @private
   */
  _parseIMEI(buffer) {
    // Ruptela stores IMEI as binary-coded decimal
    let imei = '';
    for (let i = 0; i < buffer.length; i++) {
      imei += buffer[i].toString(16).padStart(2, '0');
    }
    // Remove leading zeros and validate
    imei = imei.replace(/^0+/, '');
    return imei.length >= 14 ? imei : buffer.toString('hex');
  }

  /**
   * Get command name from ID
   * @private
   */
  _getCommandName(commandId) {
    const names = {
      [COMMANDS.RECORDS]: 'Records',
      [COMMANDS.EXTENDED_RECORDS]: 'Extended Records',
      [COMMANDS.ACK]: 'Acknowledgment',
      [COMMANDS.SMS]: 'SMS',
      [COMMANDS.IDENTIFY]: 'Identify',
      [COMMANDS.CONFIG]: 'Configuration',
      [COMMANDS.FIRMWARE]: 'Firmware',
    };
    return names[commandId] || `Unknown (0x${commandId.toString(16)})`;
  }

  /**
   * Parse records payload
   * @private
   */
  _parseRecordsPayload(buffer, offset, length, isExtended) {
    const payload = {
      recordsLeft: 0,
      numberOfRecords: 0,
      records: []
    };

    // Records left flag (1 byte)
    payload.recordsLeft = buffer.readUInt8(offset);
    offset += 1;

    // Number of records (1 byte)
    payload.numberOfRecords = buffer.readUInt8(offset);
    offset += 1;

    // Parse each record
    for (let i = 0; i < payload.numberOfRecords; i++) {
      const recordResult = this._parseRecord(buffer, offset, isExtended);
      payload.records.push(recordResult.record);
      offset = recordResult.offset;
    }

    return payload;
  }

  /**
   * Parse single record
   * @private
   */
  _parseRecord(buffer, offset, isExtended) {
    const record = {
      timestamp: null,
      timestampExtension: 0,
      recordExtension: 0,
      priority: 0,
      gps: {},
      io: {},
      eventId: 0
    };

    // Timestamp (4 bytes) - Unix timestamp in seconds
    const timestampSec = buffer.readUInt32BE(offset);
    record.timestamp = new Date(timestampSec * 1000);
    record.timestampSec = timestampSec;
    offset += 4;

    // Timestamp extension (1 byte) - for sub-second precision
    record.timestampExtension = buffer.readUInt8(offset);
    offset += 1;

    // Record extension (1 byte)
    record.recordExtension = buffer.readUInt8(offset);
    offset += 1;

    // Priority (1 byte)
    record.priority = buffer.readUInt8(offset);
    record.priorityName = ['Low', 'High', 'Panic'][record.priority] || 'Unknown';
    offset += 1;

    // GPS Data
    const gpsResult = this._parseGPS(buffer, offset);
    record.gps = gpsResult.gps;
    offset = gpsResult.offset;

    // IO Data
    const ioResult = this._parseIO(buffer, offset, isExtended);
    record.io = ioResult.io;
    record.eventId = ioResult.eventId;
    offset = ioResult.offset;

    return { record, offset };
  }

  /**
   * Parse GPS element
   * @private
   */
  _parseGPS(buffer, offset) {
    const gps = {};

    // Longitude (4 bytes)
    const lonRaw = buffer.readInt32BE(offset);
    gps.longitude = lonRaw / 10000000;
    offset += 4;

    // Latitude (4 bytes)
    const latRaw = buffer.readInt32BE(offset);
    gps.latitude = latRaw / 10000000;
    offset += 4;

    // Altitude (2 bytes)
    gps.altitude = buffer.readInt16BE(offset);
    offset += 2;

    // Angle (2 bytes) - 0.01 degree resolution
    const angleRaw = buffer.readUInt16BE(offset);
    gps.angle = angleRaw / 100;
    offset += 2;

    // Satellites (1 byte)
    gps.satellites = buffer.readUInt8(offset);
    offset += 1;

    // Speed (2 bytes) - km/h
    gps.speed = buffer.readUInt16BE(offset);
    offset += 2;

    // HDOP (1 byte)
    gps.hdop = buffer.readUInt8(offset) / 10;
    offset += 1;

    // GPS validity
    gps.valid = gps.satellites > 0 && gps.latitude !== 0 && gps.longitude !== 0;

    return { gps, offset };
  }

  /**
   * Parse IO elements
   * @private
   */
  _parseIO(buffer, offset, isExtended) {
    const io = {
      raw: {},
      parsed: {},
      unknown: []
    };

    // Event IO ID (2 bytes for extended, 1 for standard)
    const eventId = isExtended ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
    offset += isExtended ? 2 : 1;

    // Parse by byte size: 1, 2, 4, 8
    const byteSizes = [1, 2, 4, 8];

    for (const byteSize of byteSizes) {
      // Number of elements (1 byte)
      const count = buffer.readUInt8(offset);
      offset += 1;

      for (let i = 0; i < count; i++) {
        // IO ID (2 bytes for extended)
        const ioId = isExtended ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
        offset += isExtended ? 2 : 1;

        // Read value based on size
        let value;
        switch (byteSize) {
          case 1:
            value = buffer.readUInt8(offset);
            break;
          case 2:
            value = buffer.readUInt16BE(offset);
            break;
          case 4:
            value = buffer.readUInt32BE(offset);
            break;
          case 8:
            value = Number(buffer.readBigUInt64BE(offset));
            break;
        }
        offset += byteSize;

        // Store raw
        io.raw[ioId] = value;

        // Parse with definition
        const def = this.ioDefinitions[ioId];
        if (def) {
          let parsedValue = value;

          if (def.multiplier) {
            parsedValue = value * def.multiplier;
          }
          if (def.offset) {
            parsedValue = value + def.offset;
          }
          if (def.type === 'boolean') {
            parsedValue = value === 1;
          }

          io.parsed[def.name] = {
            id: ioId,
            value: parsedValue,
            rawValue: value,
            unit: def.unit || null,
            description: def.description
          };
        } else {
          io.unknown.push({ id: ioId, value, byteSize });
        }
      }
    }

    return { io, eventId, offset };
  }

  /**
   * Calculate CRC16 (Ruptela uses CRC-16-IBM)
   * @private
   */
  _calculateCRC16(buffer) {
    let crc = 0xFFFF;
    for (let i = 0; i < buffer.length; i++) {
      crc ^= buffer[i];
      for (let j = 0; j < 8; j++) {
        if (crc & 0x0001) {
          crc = (crc >> 1) ^ 0xA001;
        } else {
          crc >>= 1;
        }
      }
    }
    return crc;
  }

  /**
   * Generate acknowledgment response
   * @param {number} commandId - Original command ID
   * @param {boolean} success - Whether processing was successful
   * @returns {Buffer} - ACK packet
   */
  getAcknowledgment(commandId, success = true) {
    const ackPayload = success ? 0x01 : 0x00;
    const ackCommandId = commandId === COMMANDS.RECORDS ? 0x64 : 0x6D;
    
    // Build ACK packet
    const packet = Buffer.alloc(6);
    let offset = 0;
    
    // Packet length (2 bytes)
    packet.writeUInt16BE(2, offset);
    offset += 2;
    
    // Command ID (1 byte)
    packet.writeUInt8(ackCommandId, offset);
    offset += 1;
    
    // ACK payload (1 byte)
    packet.writeUInt8(ackPayload, offset);
    offset += 1;
    
    // CRC16 (2 bytes)
    const crc = this._calculateCRC16(packet.slice(0, 4));
    packet.writeUInt16BE(crc, offset);
    
    return packet;
  }

  /**
   * Convert to storage format
   */
  toStorageFormat(parsedData) {
    if (!parsedData.payload || !parsedData.payload.records) {
      return [];
    }

    return parsedData.payload.records.map(record => ({
      imei: parsedData.imei,
      timestamp: record.timestamp,
      timestampSec: record.timestampSec,
      priority: record.priority,
      priorityName: record.priorityName,
      latitude: record.gps.latitude,
      longitude: record.gps.longitude,
      altitude: record.gps.altitude,
      angle: record.gps.angle,
      speed: record.gps.speed,
      satellites: record.gps.satellites,
      hdop: record.gps.hdop,
      gpsValid: record.gps.valid,
      eventId: record.eventId,
      ioData: record.io.parsed,
      ioRaw: record.io.raw,
      ioUnknown: record.io.unknown
    }));
  }
}

module.exports = RuptelaParser;

// Test
if (require.main === module) {
  const parser = new RuptelaParser({ debug: true });
  
  // Sample packet structure (hex)
  console.log('Ruptela Parser initialized');
  console.log('Supported commands:', Object.keys(COMMANDS));
  console.log('IO Definitions loaded:', Object.keys(IO_DEFINITIONS).length);
}