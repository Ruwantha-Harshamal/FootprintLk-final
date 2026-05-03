const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
require('dotenv').config();

const authRoutes = require('./routes/auth');

const app = express();

// Middleware
app.use(cors());
app.use(express.json());

// Database Connection
const MONGODB_URI = process.env.MONGODB_URI || 'mongodb+srv://admin:admin@cluster0.qie35t3.mongodb.net/?appName=Cluster0';

console.log('Connecting to MongoDB...');
mongoose.connect(MONGODB_URI, {
  serverSelectionTimeoutMS: 5000, // Timeout after 5s instead of 30s
  socketTimeoutMS: 45000,
})
  .then(() => console.log('✅ MongoDB Connected to Atlas'))
  .catch(err => {
    console.error('❌ MongoDB Connection Error:', err.message);
    console.error('   Note: If you are using Atlas, ensure your IP is whitelisted.');
  });

// Routes
app.use('/api/auth', authRoutes);

// Root Endpoint
app.get('/', (req, res) => {
  res.json({ status: 'ok', message: 'MERN Auth Service is running' });
});

const PORT = process.env.PORT || 8005;

app.listen(PORT, () => {
  console.log(`Auth Service server started on port ${PORT}`);
});
