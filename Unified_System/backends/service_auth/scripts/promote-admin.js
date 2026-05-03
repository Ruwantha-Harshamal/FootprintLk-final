const mongoose = require('mongoose');
require('dotenv').config();

// Define User Schema (minimal for role update)
const UserSchema = new mongoose.Schema({
  email: String,
  role: String
});

const User = mongoose.model('User', UserSchema);

async function promoteToAdmin(email) {
  const MONGODB_URI = process.env.MONGODB_URI || 'mongodb://localhost:27017/unified_auth';
  
  try {
    await mongoose.connect(MONGODB_URI);
    console.log('Connected to MongoDB');

    const user = await User.findOne({ email: email.toLowerCase() });
    
    if (!user) {
      console.error(`User with email ${email} not found.`);
      process.exit(1);
    }

    user.role = 'admin';
    await user.save();
    
    console.log(`Successfully promoted ${email} to admin!`);
  } catch (err) {
    console.error('Error:', err);
  } finally {
    await mongoose.disconnect();
    process.exit(0);
  }
}

const email = process.argv[2];
if (!email) {
  console.log('Usage: node promote-admin.js <email>');
  process.exit(1);
}

promoteToAdmin(email);
