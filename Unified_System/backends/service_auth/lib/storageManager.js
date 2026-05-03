const fs = require('fs');
const path = require('path');
const mongoose = require('mongoose');

// File paths for local storage
const DATA_DIR = path.join(__dirname, '../data');
const USERS_FILE = path.join(DATA_DIR, 'users.json');

// Ensure data directory exists
if (!fs.existsSync(DATA_DIR)) {
  fs.mkdirSync(DATA_DIR, { recursive: true });
}

// Initialize users.json if it doesn't exist
if (!fs.existsSync(USERS_FILE)) {
  fs.writeFileSync(USERS_FILE, JSON.stringify([], null, 2));
}

class StorageManager {
  constructor() {
    this.useLocal = false;
    
    // Check connection status periodically
    setInterval(() => {
      this.checkConnection();
    }, 5000);
  }

  checkConnection() {
    if (mongoose.connection.readyState !== 1) {
      if (!this.useLocal) {
        console.warn('⚠️ MongoDB disconnected. Switching to LOCAL JSON storage mode.');
        this.useLocal = true;
      }
    } else {
      if (this.useLocal) {
        console.log('✅ MongoDB reconnected. Switching back to ATLAS mode.');
        this.useLocal = false;
      }
    }
  }

  async findOne(model, query) {
    if (!this.useLocal && mongoose.connection.readyState === 1) {
      try {
        return await model.findOne(query);
      } catch (err) {
        console.error('MongoDB query error, falling back to local:', err.message);
        this.useLocal = true;
      }
    }

    // Local JSON implementation
    const users = JSON.parse(fs.readFileSync(USERS_FILE, 'utf8'));
    const user = users.find(u => {
      for (let key in query) {
        if (u[key] !== query[key]) return false;
      }
      return true;
    });

    if (user && !user.id && user._id) user.id = user._id;
    return user;
  }

  async findById(model, id) {
    if (!this.useLocal && mongoose.connection.readyState === 1) {
      try {
        return await model.findById(id);
      } catch (err) {
        this.useLocal = true;
      }
    }

    const users = JSON.parse(fs.readFileSync(USERS_FILE, 'utf8'));
    return users.find(u => u._id === id || u.id === id);
  }

  async save(model, data) {
    if (!this.useLocal && mongoose.connection.readyState === 1) {
      try {
        const instance = new model(data);
        return await instance.save();
      } catch (err) {
        console.error('MongoDB save error, falling back to local:', err.message);
        this.useLocal = true;
      }
    }

    // Local JSON implementation
    const users = JSON.parse(fs.readFileSync(USERS_FILE, 'utf8'));
    
    // Check if user exists (for register)
    if (data.email && users.some(u => u.email === data.email)) {
      throw new Error('User already exists');
    }

    const newUser = {
      ...data,
      _id: data._id || Date.now().toString(),
      id: data._id || Date.now().toString(),
      role: data.role || 'user',
      paymentStatus: data.paymentStatus || 'unpaid',
      featureUsage: data.featureUsage || {
        'breach-detection': 0,
        'social-media': 0,
        'image-search': 0,
        'risk-scoring': 0,
        'privacy-advisor': 0,
      },
      createdAt: new Date().toISOString()
    };

    users.push(newUser);
    fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
    return newUser;
  }

  async update(model, id, updateData) {
    if (!this.useLocal && mongoose.connection.readyState === 1) {
      try {
        return await model.findByIdAndUpdate(id, updateData, { new: true });
      } catch (err) {
        this.useLocal = true;
      }
    }

    const users = JSON.parse(fs.readFileSync(USERS_FILE, 'utf8'));
    const index = users.findIndex(u => u._id === id || u.id === id);
    if (index === -1) throw new Error('User not found');

    users[index] = { ...users[index], ...updateData };
    fs.writeFileSync(USERS_FILE, JSON.stringify(users, null, 2));
    return users[index];
  }
}

module.exports = new StorageManager();
