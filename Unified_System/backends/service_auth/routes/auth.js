const express = require('express');
const bcrypt = require('bcryptjs');
const jwt = require('jsonwebtoken');
const User = require('../models/User');
const storageManager = require('../lib/storageManager');

const router = express.Router();

const JWT_SECRET = process.env.JWT_SECRET || 'fallback-secret-for-development';

// Middleware to verify JWT token
const authMiddleware = (req, res, next) => {
  const authHeader = req.header('Authorization');
  if (!authHeader) return res.status(401).json({ message: 'No token, authorization denied' });

  const token = authHeader.replace('Bearer ', '');
  if (!token) return res.status(401).json({ message: 'No token, authorization denied' });

  try {
    const decoded = jwt.verify(token, JWT_SECRET);
    req.user = decoded.user;
    next();
  } catch (err) {
    res.status(401).json({ message: 'Token is not valid' });
  }
};

// @route   POST /api/auth/register
// @desc    Register a user
router.post('/register', async (req, res) => {
  const { name, email, password } = req.body;

  try {
    let user = await storageManager.findOne(User, { email });
    if (user) {
      return res.status(400).json({ message: 'User already exists' });
    }

    const salt = await bcrypt.genSalt(10);
    const hashedPassword = await bcrypt.hash(password, salt);

    user = await storageManager.save(User, { 
      name, 
      email, 
      password: hashedPassword 
    });

    const payload = {
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role,
        paymentStatus: user.paymentStatus,
        featureUsage: user.featureUsage
      }
    };

    jwt.sign(payload, JWT_SECRET, { expiresIn: '365d' }, (err, token) => {
      if (err) throw err;
      res.json({ token, user: payload.user });
    });
  } catch (err) {
    console.error('Login error:', err);
    res.status(500).json({ message: 'Server error', error: err.message });
  }
});

// @route   POST /api/auth/login
// @desc    Authenticate user & get token
router.post('/login', async (req, res) => {
  const { email, password } = req.body;

  try {
    let user = await storageManager.findOne(User, { email });
    if (!user) {
      return res.status(400).json({ message: 'Invalid Credentials' });
    }

    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(400).json({ message: 'Invalid Credentials' });
    }

    const payload = {
      user: {
        id: user.id,
        name: user.name,
        email: user.email,
        role: user.role,
        paymentStatus: user.paymentStatus,
        featureUsage: user.featureUsage
      }
    };

    jwt.sign(payload, JWT_SECRET, { expiresIn: '365d' }, (err, token) => {
      if (err) throw err;
      res.json({ token, user: payload.user });
    });
  } catch (err) {
    console.error('Login error:', err);
    res.status(500).json({ message: 'Server error', error: err.message });
  }
});

// @route   GET /api/auth/me
// @desc    Get user data
router.get('/me', authMiddleware, async (req, res) => {
  try {
    const user = await storageManager.findById(User, req.user.id);
    if (user && user.password) delete user.password;
    res.json(user);
  } catch (err) {
    console.error('Error in /me:', err.message);
    res.status(500).json({ message: 'Server Error', error: err.message });
  }
});

// @route   POST /api/auth/logout
// @desc    Logout user
router.post('/logout', (req, res) => {
  // In a stateless JWT setup, logout is typically handled client-side by removing the token.
  // We provide this endpoint to adhere to the existing frontend API contract.
  res.json({ success: true, message: 'Logged out successfully' });
});

// @route   POST /api/auth/refresh
// @desc    Refresh token
router.post('/refresh', authMiddleware, (req, res) => {
  const payload = {
    user: req.user
  };

  jwt.sign(payload, JWT_SECRET, { expiresIn: '365d' }, (err, token) => {
    if (err) throw err;
    res.json({ token, user: payload.user });
  });
});

// @route   POST /api/auth/usage/check-and-increment
// @desc    Check usage limit and increment if allowed
router.post('/usage/check-and-increment', authMiddleware, async (req, res) => {
  const { feature } = req.body;
  
  try {
    const user = await storageManager.findById(User, req.user.id);
    if (!user) return res.status(404).json({ message: 'User not found' });

    // Ensure featureUsage exists and has the feature
    if (!user.featureUsage) user.featureUsage = new Map();

    // Logic: If paid, always allowed. If unpaid, allowed only if currentUsage < 1
    if (user.paymentStatus === 'paid') {
      const featureUsage = user.featureUsage instanceof Map ? user.featureUsage : new Map(Object.entries(user.featureUsage || {}));
      featureUsage.set(feature, (featureUsage.get(feature) || 0) + 1);
      
      await storageManager.update(User, req.user.id, { featureUsage });
      return res.json({ allowed: true, currentUsage: (featureUsage.get(feature) || 0), user });
    }

    const currentUsage = (user.featureUsage && typeof user.featureUsage.get === 'function') 
      ? (user.featureUsage.get(feature) || 0) 
      : (user.featureUsage ? user.featureUsage[feature] || 0 : 0);

    if (currentUsage < 1) {
      const featureUsage = user.featureUsage instanceof Map ? user.featureUsage : new Map(Object.entries(user.featureUsage || {}));
      featureUsage.set(feature, currentUsage + 1);
      
      await storageManager.update(User, req.user.id, { featureUsage });
      return res.json({ allowed: true, currentUsage: currentUsage + 1, user });
    }

    return res.status(403).json({ 
      allowed: false, 
      message: 'Usage limit reached for this feature. Please upgrade to Pro.' 
    });
  } catch (err) {
    console.error('Usage check error:', err.message);
    res.status(500).json({ message: 'Server Error', error: err.message });
  }
});

// @route   POST /api/auth/mock-payment
// @desc    Mock a successful payment
router.post('/mock-payment', authMiddleware, async (req, res) => {
  try {
    const user = await storageManager.findById(User, req.user.id);
    if (!user) return res.status(404).json({ message: 'User not found' });

    const updatedUser = await storageManager.update(User, req.user.id, { paymentStatus: 'paid' });

    res.json({ success: true, message: 'Payment successful! You are now a Pro user.', user: updatedUser });
  } catch (err) {
    console.error('Payment error:', err.message);
    res.status(500).json({ message: 'Server Error', error: err.message });
  }
});

module.exports = router;
