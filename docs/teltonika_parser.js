/**
 * Teltonika AVL Protocol Parser
 * Supports Codec 8 and Codec 8 Extended (8E)
 * 
 * Reference: https://wiki.teltonika-gps.com/view/Codec
 */

const EventEmitter = require('events');

// IO Parameter definitions for common Teltonika parameters
const IO_DEFINITIONS = {
  // 1-byte IO elements
  1: { name: 'din1', description: 'Digital Input 1', type: 'boolean' },
  2: { name: 'din2', description: 'Digital Input 2', type: 'boolean' },
  3: { name: 'din3', description: 'Digital Input 3', type: 'boolean' },
  9: { name: 'analog_input_1', description: 'Analog Input 1', unit: 'mV' },
  21: { name: 'gsm_signal', description: 'GSM Signal Strength', unit: 'dBm' },
  24: { name: 'speed_from_can', description: 'Speed from CAN', unit: 'km/h' },
  66: { name: 'external_voltage', description: 'External Voltage', unit: 'mV', multiplier: 0.001 },
  67: { name: 'battery_voltage', description: 'Battery Voltage', unit: 'mV', multiplier: 0.001 },
  68: { name: 'battery_current', description: 'Battery Current', unit: 'mA' },
  69: { name: 'gnss_status', description: 'GNSS Status', type: 'enum', values: { 0: 'Off', 1: 'On no fix', 2: 'On with fix', 3: 'Sleep' } },
  80: { name: 'data_mode', description: 'Data Mode', type: 'enum' },
  113: { name: 'battery_level', description: 'Battery Level', unit: '%' },
  181: { name: 'gnss_pdop', description: 'GNSS PDOP', multiplier: 0.1 },
  182: { name: 'gnss_hdop', description: 'GNSS HDOP', multiplier: 0.1 },
  239: { name: 'ignition', description: 'Ignition', type: 'boolean' },
  240: { name: 'movement', description: 'Movement Sensor', type: 'boolean' },
  
  // 2-byte IO elements
  12: { name: 'fuel_used_gps', description: 'Fuel Used GPS', unit: 'L', multiplier: 0.1 },
  13: { name: 'avg_fuel_use', description: 'Average Fuel Use', unit: 'L/100km', multiplier: 0.1 },
  16: { name: 'odometer', description: 'Total Odometer', unit: 'km' },
  17: { name: 'axis_x', description: 'Accelerometer X', unit: 'mG' },
  18: { name: 'axis_y', description: 'Accelerometer Y', unit: 'mG' },
  19: { name: 'axis_z', description: 'Accelerometer Z', unit: 'mG' },
  200: { name: 'sleep_mode', description: 'Sleep Mode', type: 'enum' },
  
  // 4-byte IO elements
  72: { name: 'dallas_temp_1', description: 'Dallas Temperature 1', unit: '°C', multiplier: 0.1 },
  73: { name: 'dallas_temp_2', description: 'Dallas Temperature 2', unit: '°C', multiplier: 0.1 },
  74: { name: 'dallas_temp_3', description: 'Dallas Temperature 3', unit: '°C', multiplier: 0.1 },
  75: { name: 'dallas_temp_4', description: 'Dallas Temperature 4', unit: '°C', multiplier: 0.1 },
  199: { name: 'trip_odometer', description: 'Trip Odometer', unit: 'm' },
  
  // 8-byte IO elements
  10: { name: 'sd_status', description: 'SD Status', type: 'enum' },
  
  // CAN/OBD Parameters (Codec 8E extended IDs)
  449: { name: 'engine_rpm', description: 'Engine RPM', unit: 'rpm' },
  450: { name: 'fuel_level', description: 'Fuel Level', unit: '%' },
  451: { name: 'coolant_temp', description: 'Engine Coolant Temperature', unit: '°C' },
  452: { name: 'vehicle_speed', description: 'Vehicle Speed from CAN', unit: 'km/h' },
};

class TeltonikaParser extends EventEmitter {
  constructor(options = {}) {
    super();
    this.ioDefinitions = { ...IO_DEFINITIONS, ...options.customIO };
    this.debug = options.debug || false;
  }

  /**
   * Parse IMEI from initial connection
   * @param {Buffer} buffer - Raw buffer containing IMEI
   * @returns {string|null} - IMEI string or null
   */
  parseIMEI(buffer) {
    if (buffer.length < 2) return null;
    
    const imeiLength = buffer.readUInt16BE(0);
    if (buffer.length < 2 + imeiLength) return null;
    
    const imei = buffer.slice(2, 2 + imeiLength).toString('ascii');
    
    // Validate IMEI (should be 15 digits)
    if (!/^\d{15}$/.test(imei)) {
      this.emit('error', new Error(`Invalid IMEI format: ${imei}`));
      return null;
    }
    
    return imei;
  }

  /**
   * Generate IMEI acceptance response
   * @param {boolean} accept - Whether to accept the device
   * @returns {Buffer} - Response buffer
   */
  getIMEIResponse(accept = true) {
    return Buffer.from([accept ? 0x01 : 0x00]);
  }

  /**
   * Parse complete AVL data packet
   * @param {Buffer} buffer - Raw AVL data buffer
   * @returns {Object} - Parsed data object
   */
  parse(buffer) {
    try {
      const result = {
        preamble: null,
        dataLength: 0,
        codecId: 0,
        numberOfData: 0,
        records: [],
        numberOfDataEnd: 0,
        crc: 0,
        isValid: false
      };

      let offset = 0;

      // Preamble (4 bytes of zeros)
      result.preamble = buffer.readUInt32BE(offset);
      offset += 4;

      // Data field length (4 bytes)
      result.dataLength = buffer.readUInt32BE(offset);
      offset += 4;

      // Codec ID (1 byte) - 0x08 for Codec 8, 0x8E for Codec 8 Extended
      result.codecId = buffer.readUInt8(offset);
      offset += 1;

      const isCodec8E = result.codecId === 0x8E;

      // Number of Data records (1 byte)
      result.numberOfData = buffer.readUInt8(offset);
      offset += 1;

      // Parse each AVL record
      for (let i = 0; i < result.numberOfData; i++) {
        const recordResult = this._parseAVLRecord(buffer, offset, isCodec8E);
        result.records.push(recordResult.record);
        offset = recordResult.offset;
      }

      // Number of Data at end (1 byte) - should match
      result.numberOfDataEnd = buffer.readUInt8(offset);
      offset += 1;

      // CRC-16 (4 bytes)
      result.crc = buffer.readUInt32BE(offset);

      // Validate
      result.isValid = result.numberOfData === result.numberOfDataEnd && 
                       result.preamble === 0;

      // Calculate expected CRC
      const dataForCRC = buffer.slice(8, 8 + result.dataLength);
      const calculatedCRC = this._calculateCRC16(dataForCRC);
      result.crcValid = calculatedCRC === result.crc;

      return result;

    } catch (error) {
      this.emit('error', error);
      return { isValid: false, error: error.message };
    }
  }

  /**
   * Parse single AVL record
   * @private
   */
  _parseAVLRecord(buffer, offset, isCodec8E) {
    const record = {
      timestamp: null,
      priority: 0,
      gps: {},
      io: {},
      eventId: 0
    };

    // Timestamp (8 bytes) - milliseconds since epoch
    const timestampMs = buffer.readBigUInt64BE(offset);
    record.timestamp = new Date(Number(timestampMs));
    record.timestampMs = Number(timestampMs);
    offset += 8;

    // Priority (1 byte)
    record.priority = buffer.readUInt8(offset);
    record.priorityName = ['Low', 'High', 'Panic'][record.priority] || 'Unknown';
    offset += 1;

    // GPS Element
    const gpsResult = this._parseGPSElement(buffer, offset);
    record.gps = gpsResult.gps;
    offset = gpsResult.offset;

    // IO Element
    const ioResult = this._parseIOElement(buffer, offset, isCodec8E);
    record.io = ioResult.io;
    record.eventId = ioResult.eventId;
    offset = ioResult.offset;

    return { record, offset };
  }

  /**
   * Parse GPS element
   * @private
   */
  _parseGPSElement(buffer, offset) {
    const gps = {};

    // Longitude (4 bytes) - needs conversion
    const lonRaw = buffer.readInt32BE(offset);
    gps.longitude = lonRaw / 10000000;
    offset += 4;

    // Latitude (4 bytes) - needs conversion
    const latRaw = buffer.readInt32BE(offset);
    gps.latitude = latRaw / 10000000;
    offset += 4;

    // Altitude (2 bytes) - meters above sea level
    gps.altitude = buffer.readInt16BE(offset);
    offset += 2;

    // Angle (2 bytes) - degrees from north, clockwise
    gps.angle = buffer.readUInt16BE(offset);
    offset += 2;

    // Satellites (1 byte)
    gps.satellites = buffer.readUInt8(offset);
    offset += 1;

    // Speed (2 bytes) - km/h
    gps.speed = buffer.readUInt16BE(offset);
    offset += 2;

    // GPS validity check
    gps.valid = gps.satellites > 0 && gps.latitude !== 0 && gps.longitude !== 0;

    return { gps, offset };
  }

  /**
   * Parse IO element
   * @private
   */
  _parseIOElement(buffer, offset, isCodec8E) {
    const io = {
      raw: {},      // Raw values
      parsed: {},   // Parsed with names and units
      unknown: []   // Unknown IO IDs
    };

    // Event IO ID
    const eventId = isCodec8E ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
    offset += isCodec8E ? 2 : 1;

    // Total IO elements count
    const totalIO = isCodec8E ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
    offset += isCodec8E ? 2 : 1;

    // Parse IO elements by byte size
    const byteSizes = [1, 2, 4, 8];
    
    for (const byteSize of byteSizes) {
      // Number of elements of this size
      const count = isCodec8E ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
      offset += isCodec8E ? 2 : 1;

      for (let i = 0; i < count; i++) {
        // IO ID
        const ioId = isCodec8E ? buffer.readUInt16BE(offset) : buffer.readUInt8(offset);
        offset += isCodec8E ? 2 : 1;

        // IO Value based on byte size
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

        // Store raw value
        io.raw[ioId] = value;

        // Parse with definition if available
        const def = this.ioDefinitions[ioId];
        if (def) {
          let parsedValue = value;
          
          // Apply multiplier if defined
          if (def.multiplier) {
            parsedValue = value * def.multiplier;
          }
          
          // Handle boolean type
          if (def.type === 'boolean') {
            parsedValue = value === 1;
          }
          
          // Handle enum type
          if (def.type === 'enum' && def.values) {
            parsedValue = def.values[value] || value;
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

    // Codec 8E might have variable length IO (NX)
    if (isCodec8E) {
      const nxCount = buffer.readUInt16BE(offset);
      offset += 2;
      
      for (let i = 0; i < nxCount; i++) {
        const ioId = buffer.readUInt16BE(offset);
        offset += 2;
        const length = buffer.readUInt16BE(offset);
        offset += 2;
        const value = buffer.slice(offset, offset + length);
        offset += length;
        
        io.raw[`nx_${ioId}`] = value.toString('hex');
      }
    }

    return { io, eventId, offset };
  }

  /**
   * Calculate CRC-16
   * @private
   */
  _calculateCRC16(buffer) {
    let crc = 0;
    for (let i = 0; i < buffer.length; i++) {
      crc ^= buffer[i] << 8;
      for (let j = 0; j < 8; j++) {
        if (crc & 0x8000) {
          crc = (crc << 1) ^ 0xA001;
        } else {
          crc <<= 1;
        }
      }
    }
    return crc & 0xFFFF;
  }

  /**
   * Generate acknowledgment response
   * @param {number} numberOfRecords - Number of records received
   * @returns {Buffer} - Acknowledgment buffer
   */
  getAcknowledgment(numberOfRecords) {
    const buffer = Buffer.alloc(4);
    buffer.writeUInt32BE(numberOfRecords, 0);
    return buffer;
  }

  /**
   * Convert parsed data to simplified JSON for storage
   * @param {Object} parsedData - Output from parse()
   * @param {string} imei - Device IMEI
   * @returns {Array} - Array of simplified records
   */
  toStorageFormat(parsedData, imei) {
    return parsedData.records.map(record => ({
      imei,
      timestamp: record.timestamp,
      timestampMs: record.timestampMs,
      priority: record.priority,
      priorityName: record.priorityName,
      latitude: record.gps.latitude,
      longitude: record.gps.longitude,
      altitude: record.gps.altitude,
      angle: record.gps.angle,
      speed: record.gps.speed,
      satellites: record.gps.satellites,
      gpsValid: record.gps.valid,
      eventId: record.eventId,
      ioData: record.io.parsed,
      ioRaw: record.io.raw,
      ioUnknown: record.io.unknown
    }));
  }
}

// Export for use
module.exports = TeltonikaParser;

// Example usage and test
if (require.main === module) {
  const parser = new TeltonikaParser({ debug: true });
  
  // Example packet (Codec 8)
  const samplePacket = Buffer.from(
    '00000000000000438E0200000186A0000000000E48B4FF20B8D8BF005200BD07000000' +
    '0303F001EF0115030000000000000186A1000000000E48B4FE20B8D8C0005200BD07' +
    '0000000303F001EF011503000000000000020065D5',
    'hex'
  );
  
  console.log('Teltonika AVL Parser Test');
  console.log('='.repeat(50));
  
  // Parse IMEI example
  const imeiBuffer = Buffer.from('000F333536333037303432343431303133', 'hex');
  const imei = parser.parseIMEI(imeiBuffer);
  console.log('Parsed IMEI:', imei);
  
  console.log('\nParser ready for integration!');
}