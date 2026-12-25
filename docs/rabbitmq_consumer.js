/**
 * RabbitMQ Consumer for AVL Data
 * Consumes parsed AVL data from Elixir engine and processes for analytics
 */

const amqp = require('amqplib');
const { Pool } = require('pg');
const { spawn } = require('child_process');
const EventEmitter = require('events');

class AVLDataConsumer extends EventEmitter {
  constructor(config) {
    super();
    this.config = {
      rabbitmq: {
        url: config.rabbitmqUrl || 'amqp://localhost',
        queue: config.queue || 'avl_data',
        exchange: config.exchange || 'avl_exchange',
        routingKey: config.routingKey || 'avl.#',
        prefetch: config.prefetch || 100,
      },
      database: {
        connectionString: config.databaseUrl,
        ...config.database
      },
      logai: {
        enabled: config.logaiEnabled || false,
        pythonPath: config.pythonPath || 'python3',
        scriptPath: config.logaiScriptPath || './intelligence/anomaly-detector.py',
        batchSize: config.logaiBatchSize || 100,
      }
    };

    this.connection = null;
    this.channel = null;
    this.pool = null;
    this.logaiBatch = [];
    this.isProcessing = false;
  }

  async initialize() {
    // Initialize database pool
    this.pool = new Pool(this.config.database);
    
    // Test database connection
    const client = await this.pool.connect();
    await client.query('SELECT NOW()');
    client.release();
    console.log('✓ Database connection established');

    // Initialize RabbitMQ connection
    this.connection = await amqp.connect(this.config.rabbitmq.url);
    this.channel = await this.connection.createChannel();
    
    // Setup exchange and queue
    await this.channel.assertExchange(this.config.rabbitmq.exchange, 'topic', { durable: true });
    await this.channel.assertQueue(this.config.rabbitmq.queue, { durable: true });
    await this.channel.bindQueue(
      this.config.rabbitmq.queue,
      this.config.rabbitmq.exchange,
      this.config.rabbitmq.routingKey
    );
    
    // Set prefetch for fair dispatch
    await this.channel.prefetch(this.config.rabbitmq.prefetch);
    
    console.log('✓ RabbitMQ connection established');
    console.log(`  Queue: ${this.config.rabbitmq.queue}`);
    console.log(`  Exchange: ${this.config.rabbitmq.exchange}`);

    // Setup connection error handlers
    this.connection.on('error', (err) => {
      console.error('RabbitMQ connection error:', err);
      this.emit('error', err);
    });

    this.connection.on('close', () => {
      console.log('RabbitMQ connection closed');
      this.emit('disconnected');
    });

    return this;
  }

  async startConsuming() {
    console.log('Starting AVL data consumer...');
    
    await this.channel.consume(this.config.rabbitmq.queue, async (msg) => {
      if (msg === null) return;

      try {
        const content = JSON.parse(msg.content.toString());
        const routingKey = msg.fields.routingKey;
        
        // Process the AVL data
        await this.processAVLData(content, routingKey);
        
        // Acknowledge message
        this.channel.ack(msg);
        
        this.emit('processed', { success: true, data: content });
        
      } catch (error) {
        console.error('Error processing message:', error);
        
        // Reject and don't requeue if parsing error
        if (error.name === 'SyntaxError') {
          this.channel.nack(msg, false, false);
        } else {
          // Requeue for other errors
          this.channel.nack(msg, false, true);
        }
        
        this.emit('error', error);
      }
    });

    console.log('✓ Consumer started, waiting for messages...');
  }

  async processAVLData(data, routingKey) {
    const startTime = Date.now();
    
    // Determine device type from routing key or data
    const deviceType = this.detectDeviceType(data, routingKey);
    
    // Normalize data to common format
    const normalized = this.normalizeAVLData(data, deviceType);
    
    // Store in database
    await this.storeAVLData(normalized);
    
    // Add to LogAI batch for anomaly detection
    if (this.config.logai.enabled) {
      this.addToLogAIBatch(normalized);
    }
    
    // Emit metrics
    const processingTime = Date.now() - startTime;
    this.emit('metrics', {
      processingTimeMs: processingTime,
      deviceType,
      recordCount: normalized.length
    });
  }

  detectDeviceType(data, routingKey) {
    // From routing key: avl.teltonika.data or avl.ruptela.data
    if (routingKey.includes('teltonika')) return 'teltonika';
    if (routingKey.includes('ruptela')) return 'ruptela';
    
    // From data structure
    if (data.codecId) return 'teltonika';
    if (data.commandId) return 'ruptela';
    
    return 'unknown';
  }

  normalizeAVLData(data, deviceType) {
    // Handle array of records or single record
    const records = Array.isArray(data.records) ? data.records : 
                    data.payload?.records ? data.payload.records : 
                    [data];

    return records.map(record => ({
      // Common fields
      deviceId: data.imei || data.deviceId,
      deviceType,
      timestamp: new Date(record.timestamp || record.timestampMs),
      
      // GPS data
      latitude: record.gps?.latitude || record.latitude,
      longitude: record.gps?.longitude || record.longitude,
      altitude: record.gps?.altitude || record.altitude || 0,
      speed: record.gps?.speed || record.speed || 0,
      angle: record.gps?.angle || record.angle || 0,
      satellites: record.gps?.satellites || record.satellites || 0,
      gpsValid: record.gps?.valid ?? (record.satellites > 0),
      
      // Priority
      priority: record.priority || 0,
      
      // IO Data (already parsed)
      ioData: record.io?.parsed || record.ioData || {},
      ioRaw: record.io?.raw || record.ioRaw || {},
      
      // Event
      eventId: record.eventId || 0,
      
      // Original data for debugging
      raw: data
    }));
  }

  async storeAVLData(records) {
    const client = await this.pool.connect();
    
    try {
      await client.query('BEGIN');
      
      for (const record of records) {
        // Ensure device exists
        await client.query(`
          INSERT INTO devices (imei, device_type, last_seen)
          VALUES ($1, $2, $3)
          ON CONFLICT (imei) 
          DO UPDATE SET last_seen = $3, device_type = $2
        `, [record.deviceId, record.deviceType, record.timestamp]);
        
        // Insert AVL data
        await client.query(`
          INSERT INTO avl_data (
            device_id, timestamp, latitude, longitude, altitude,
            speed, angle, satellites, gps_valid, priority,
            event_id, io_data, io_raw
          )
          SELECT d.id, $2, $3, $4, $5, $6, $7, $8, $9, $10, $11, $12, $13
          FROM devices d WHERE d.imei = $1
        `, [
          record.deviceId,
          record.timestamp,
          record.latitude,
          record.longitude,
          record.altitude,
          record.speed,
          record.angle,
          record.satellites,
          record.gpsValid,
          record.priority,
          record.eventId,
          JSON.stringify(record.ioData),
          JSON.stringify(record.ioRaw)
        ]);
        
        // Update device statistics
        await this.updateDeviceStats(client, record);
      }
      
      await client.query('COMMIT');
      
    } catch (error) {
      await client.query('ROLLBACK');
      throw error;
    } finally {
      client.release();
    }
  }

  async updateDeviceStats(client, record) {
    // Check for significant events and create alerts
    const ioData = record.ioData;
    
    // Speed alert
    if (record.speed > 120) {
      await this.createAlert(client, record.deviceId, 'OVERSPEED', {
        speed: record.speed,
        limit: 120
      });
    }
    
    // Battery low alert
    if (ioData.battery_level?.value < 20) {
      await this.createAlert(client, record.deviceId, 'LOW_BATTERY', {
        level: ioData.battery_level.value
      });
    }
    
    // Harsh braking (detected via acceleration)
    if (ioData.acceleration_x?.value && Math.abs(ioData.acceleration_x.value) > 800) {
      await this.createAlert(client, record.deviceId, 'HARSH_BRAKING', {
        acceleration: ioData.acceleration_x.value
      });
    }
  }

  async createAlert(client, deviceId, alertType, context) {
    await client.query(`
      INSERT INTO alerts (device_id, alert_type, severity, context, triggered_at)
      SELECT d.id, $2, $3, $4, NOW()
      FROM devices d WHERE d.imei = $1
      ON CONFLICT DO NOTHING
    `, [deviceId, alertType, 'MEDIUM', JSON.stringify(context)]);
  }

  addToLogAIBatch(records) {
    this.logaiBatch.push(...records);
    
    // Process batch when threshold reached
    if (this.logaiBatch.length >= this.config.logai.batchSize) {
      this.processLogAIBatch();
    }
  }

  async processLogAIBatch() {
    if (this.isProcessing || this.logaiBatch.length === 0) return;
    
    this.isProcessing = true;
    const batch = this.logaiBatch.splice(0, this.config.logai.batchSize);
    
    try {
      const anomalies = await this.runLogAIAnalysis(batch);
      
      if (anomalies.length > 0) {
        await this.storeAnomalies(anomalies);
        this.emit('anomalies', anomalies);
      }
      
    } catch (error) {
      console.error('LogAI analysis error:', error);
      this.emit('error', error);
    } finally {
      this.isProcessing = false;
    }
  }

  runLogAIAnalysis(batch) {
    return new Promise((resolve, reject) => {
      const python = spawn(this.config.logai.pythonPath, [
        this.config.logai.scriptPath,
        '--mode', 'detect'
      ]);

      let stdout = '';
      let stderr = '';

      // Send data to Python script
      python.stdin.write(JSON.stringify(batch));
      python.stdin.end();

      python.stdout.on('data', (data) => {
        stdout += data.toString();
      });

      python.stderr.on('data', (data) => {
        stderr += data.toString();
      });

      python.on('close', (code) => {
        if (code !== 0) {
          reject(new Error(`LogAI process exited with code ${code}: ${stderr}`));
        } else {
          try {
            const result = JSON.parse(stdout);
            resolve(result.anomalies || []);
          } catch (e) {
            reject(new Error(`Failed to parse LogAI output: ${stdout}`));
          }
        }
      });
    });
  }

  async storeAnomalies(anomalies) {
    const client = await this.pool.connect();
    
    try {
      for (const anomaly of anomalies) {
        await client.query(`
          INSERT INTO anomalies (
            device_id, anomaly_type, severity, 
            detected_at, context, score
          )
          SELECT d.id, $2, $3, $4, $5, $6
          FROM devices d WHERE d.imei = $1
        `, [
          anomaly.deviceId,
          anomaly.type,
          anomaly.severity,
          new Date(),
          JSON.stringify(anomaly.context),
          anomaly.score
        ]);
      }
    } finally {
      client.release();
    }
  }

  async shutdown() {
    console.log('Shutting down consumer...');
    
    // Process remaining LogAI batch
    if (this.logaiBatch.length > 0) {
      await this.processLogAIBatch();
    }
    
    // Close connections
    if (this.channel) await this.channel.close();
    if (this.connection) await this.connection.close();
    if (this.pool) await this.pool.end();
    
    console.log('Consumer shutdown complete');
  }
}

// ============================================
// LogAI Bridge - Python Integration
// ============================================

class LogAIBridge {
  constructor(config) {
    this.pythonPath = config.pythonPath || 'python3';
    this.modelPath = config.modelPath || './models';
    this.configPath = config.configPath || './intelligence/configs';
  }

  async detectAnomalies(records, options = {}) {
    const config = {
      algorithm: options.algorithm || 'isolation_forest',
      contamination: options.contamination || 0.05,
      features: options.features || ['speed', 'acceleration', 'fuel_level']
    };

    return new Promise((resolve, reject) => {
      const script = `
import sys
import json
import numpy as np
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler

# Read input
data = json.loads(sys.stdin.read())
records = data['records']
config = data['config']

# Extract features
features = []
for record in records:
    io = record.get('ioData', {})
    feat = [
        record.get('speed', 0),
        io.get('acceleration_x', {}).get('value', 0) if isinstance(io.get('acceleration_x'), dict) else 0,
        io.get('fuel_level', {}).get('value', 50) if isinstance(io.get('fuel_level'), dict) else 50,
        io.get('engine_rpm', {}).get('value', 0) if isinstance(io.get('engine_rpm'), dict) else 0,
    ]
    features.append(feat)

X = np.array(features)

# Handle edge cases
if len(X) < 10:
    print(json.dumps({'anomalies': [], 'message': 'Insufficient data'}))
    sys.exit(0)

# Normalize
scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

# Detect anomalies
model = IsolationForest(
    contamination=config.get('contamination', 0.05),
    random_state=42
)
predictions = model.fit_predict(X_scaled)
scores = model.decision_function(X_scaled)

# Build results
anomalies = []
for i, (pred, score) in enumerate(zip(predictions, scores)):
    if pred == -1:  # Anomaly
        anomalies.append({
            'index': i,
            'deviceId': records[i].get('deviceId'),
            'timestamp': records[i].get('timestamp'),
            'type': 'BEHAVIORAL_ANOMALY',
            'severity': 'HIGH' if score < -0.5 else 'MEDIUM',
            'score': float(score),
            'context': {
                'speed': records[i].get('speed'),
                'features': features[i]
            }
        })

print(json.dumps({'anomalies': anomalies, 'total': len(records), 'detected': len(anomalies)}))
`;

      const python = spawn(this.pythonPath, ['-c', script]);
      let stdout = '', stderr = '';

      python.stdin.write(JSON.stringify({ records, config }));
      python.stdin.end();

      python.stdout.on('data', d => stdout += d);
      python.stderr.on('data', d => stderr += d);

      python.on('close', code => {
        if (code !== 0) reject(new Error(stderr));
        else resolve(JSON.parse(stdout));
      });
    });
  }

  async trainModel(trainingData, modelName) {
    // Train custom model for specific fleet/vehicle
    console.log(`Training model: ${modelName}`);
    // Implementation would save model to modelPath
  }
}

// ============================================
// Main Entry Point
// ============================================

async function main() {
  require('dotenv').config();

  const consumer = new AVLDataConsumer({
    rabbitmqUrl: process.env.RABBITMQ_URL || 'amqp://localhost',
    queue: process.env.AVL_QUEUE || 'avl_parsed_data',
    exchange: process.env.AVL_EXCHANGE || 'avl_exchange',
    database: {
      user: process.env.DB_USER,
      host: process.env.DB_HOST,
      database: process.env.DB_NAME,
      password: process.env.DB_PASSWORD,
      port: process.env.DB_PORT
    },
    logaiEnabled: process.env.LOGAI_ENABLED === 'true',
    logaiBatchSize: parseInt(process.env.LOGAI_BATCH_SIZE) || 100
  });

  // Event handlers
  consumer.on('processed', ({ data }) => {
    console.log(`Processed: ${data.imei || 'unknown'}`);
  });

  consumer.on('anomalies', (anomalies) => {
    console.log(`Detected ${anomalies.length} anomalies`);
  });

  consumer.on('error', (error) => {
    console.error('Consumer error:', error);
  });

  consumer.on('metrics', (metrics) => {
    console.log(`Processing time: ${metrics.processingTimeMs}ms`);
  });

  // Graceful shutdown
  process.on('SIGINT', async () => {
    await consumer.shutdown();
    process.exit(0);
  });

  process.on('SIGTERM', async () => {
    await consumer.shutdown();
    process.exit(0);
  });

  // Start
  await consumer.initialize();
  await consumer.startConsuming();
}

// Export modules
module.exports = { AVLDataConsumer, LogAIBridge };

// Run if main
if (require.main === module) {
  main().catch(console.error);
}