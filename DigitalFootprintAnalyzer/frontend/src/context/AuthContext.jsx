// =============================================================================
// AUTH CONTEXT
// =============================================================================
// Provides authentication state throughout the application.
// Manages user login status and user information.
// =============================================================================

import React, { createContext, useContext, useState } from 'react';

// Create the Auth Context
const AuthContext = createContext();

// Auth Provider Component
export const AuthProvider = ({ children }) => {
  // For this demo, we'll assume the user is always logged in
  const [user, setUser] = useState({
    id: 1,
    username: 'demo_user',
    email: 'demo@example.com'
  });

  // Context value
  const value = {
    user,
    isAuthenticated: true,
    login: () => {}, // Placeholder
    logout: () => {} // Placeholder
  };

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
};

// Custom hook to use the Auth Context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};