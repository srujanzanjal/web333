import React, { createContext, useContext, useState, ReactNode, useEffect } from 'react';
import { useAccount, useSignMessage } from 'wagmi';
import { SiweMessage } from 'siwe';
import { apiService } from '../services/api';

interface AuthContextType {
  user: any;
  isConnected: boolean;
  isLoading: boolean;
  signIn: () => Promise<void>;
  disconnect: () => void;
}

const AuthContext = createContext<AuthContextType | undefined>(undefined);

interface AuthProviderProps {
  children: ReactNode;
}

export const AuthProvider: React.FC<AuthProviderProps> = ({ children }) => {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const { address, isConnected: wagmiConnected } = useAccount();
  const { signMessageAsync } = useSignMessage();

  // Check for existing auth token on mount
  useEffect(() => {
    const token = localStorage.getItem('auth_token');
    console.log('AuthProvider: Checking existing token:', !!token, 'Address:', address);
    if (token && address) {
      // Verify token is still valid by making a request
      apiService.getProfile()
        .then((profile) => {
          console.log('AuthProvider: Profile loaded successfully:', profile);
          setUser(profile);
        })
        .catch((error) => {
          console.log('AuthProvider: Token invalid, clearing:', error);
          // Token is invalid, clear it
          localStorage.removeItem('auth_token');
        });
    }
  }, [address]);

  // Update user when wallet connects/disconnects
  useEffect(() => {
    console.log('AuthProvider: Wallet state changed - connected:', wagmiConnected, 'address:', address);
    if (wagmiConnected && address) {
      // Wallet is connected, try to authenticate
      const token = localStorage.getItem('auth_token');
      console.log('AuthProvider: Wallet connected, checking token:', !!token);
      if (token) {
        // Try to get profile with existing token
        apiService.getProfile()
          .then((profile) => {
            console.log('AuthProvider: Profile loaded on wallet connect:', profile);
            setUser(profile);
          })
          .catch((error) => {
            console.log('AuthProvider: Token invalid on wallet connect, clearing:', error);
            // Token is invalid, clear it
            localStorage.removeItem('auth_token');
            setUser(null);
          });
      }
    } else {
      // Wallet disconnected
      console.log('AuthProvider: Wallet disconnected, clearing user');
      setUser(null);
      localStorage.removeItem('auth_token');
    }
  }, [wagmiConnected, address]);

  const signIn = async () => {
    if (!address) {
      alert('Please connect your wallet first');
      return;
    }

    console.log('AuthProvider: Starting sign in process for address:', address);
    setIsLoading(true);
    try {
      // Create SIWE message
      const message = new SiweMessage({
        domain: window.location.host,
        address: address,
        statement: 'Welcome to CosmicFit! Click to sign in and accept the CosmicFit Terms of Service.',
        uri: window.location.origin,
        version: '1',
        chainId: 1,
        nonce: Math.random().toString(36).substring(2, 15),
      });

      const messageToSign = message.prepareMessage();
      console.log('AuthProvider: SIWE message created:', messageToSign);
      
      // Sign the message
      const signature = await signMessageAsync({ message: messageToSign });
      console.log('AuthProvider: Message signed, signature:', signature);
      
      // Send to backend for verification
      const response = await fetch('http://localhost:9000/auth/siwe', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          message: messageToSign, 
          signature: signature 
        }),
      });
      
      console.log('AuthProvider: Backend response status:', response.status);
      
      if (response.ok) {
        const authResponse = await response.json();
        console.log('AuthProvider: Auth response received:', authResponse);
        localStorage.setItem('auth_token', authResponse.token);
        
        // Get user profile
        const profile = await apiService.getProfile();
        console.log('AuthProvider: Profile loaded after sign in:', profile);
        setUser(profile);
      } else {
        const errorText = await response.text();
        console.error('AuthProvider: Authentication failed:', response.status, errorText);
        throw new Error('Authentication failed');
      }
      
    } catch (error) {
      console.error('AuthProvider: Sign in failed:', error);
      alert('Failed to sign in. Please try again.');
    } finally {
      setIsLoading(false);
    }
  };

  const disconnect = () => {
    setUser(null);
    localStorage.removeItem('auth_token');
  };

  // User is connected if wallet is connected AND user is authenticated
  const isConnected = wagmiConnected && !!user;

  return (
    <AuthContext.Provider value={{ 
      user, 
      isConnected, 
      isLoading, 
      signIn, 
      disconnect 
    }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
};