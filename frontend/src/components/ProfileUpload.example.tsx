/**
 * Example usage of ProfileUpload component
 * This demonstrates how to integrate the component into the main application
 */

import React from 'react';
import ProfileUpload from './ProfileUpload';
import { SessionProvider } from '../contexts/SessionContext';

const ProfileUploadExample: React.FC = () => {
  const handleUploadComplete = () => {
    console.log('Profile upload completed successfully');
    // Navigate to next step or update UI state
  };

  return (
    <SessionProvider>
      <div className="max-w-3xl mx-auto p-8">
        <ProfileUpload onUploadComplete={handleUploadComplete} />
      </div>
    </SessionProvider>
  );
};

export default ProfileUploadExample;

/**
 * Integration into main App.tsx:
 * 
 * import ProfileUpload from './components/ProfileUpload';
 * import { SessionProvider } from './contexts/SessionContext';
 * 
 * function App() {
 *   return (
 *     <SessionProvider>
 *       <div className="min-h-screen bg-white">
 *         <div className="max-w-7xl mx-auto px-8 py-8">
 *           <header className="mb-8">
 *             <h1 className="text-3xl font-semibold text-text-primary">
 *               AI CV Builder
 *             </h1>
 *           </header>
 *           <main>
 *             <ProfileUpload onUploadComplete={() => {
 *               // Move to next step
 *             }} />
 *           </main>
 *         </div>
 *       </div>
 *     </SessionProvider>
 *   );
 * }
 */
