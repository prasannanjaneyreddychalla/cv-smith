/**
 * Profile upload component with drag-and-drop support
 * Supports PDF, Markdown, and plain text files up to 10 MB
 */

import React, { useState, useRef } from 'react';
import { apiClient } from '../api/client';
import { useSession } from '../contexts/SessionContext';

interface UploadedFile {
  name: string;
  size: number;
  file: File;
}

interface ProfileUploadProps {
  onUploadComplete?: () => void;
}

const ProfileUpload: React.FC<ProfileUploadProps> = ({ onUploadComplete }) => {
  const { setProfileSections } = useSession();
  const [uploadedFiles, setUploadedFiles] = useState<UploadedFile[]>([]);
  const [detectedSections, setDetectedSections] = useState<string[]>([]);
  const [isDragging, setIsDragging] = useState(false);
  const [isUploading, setIsUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const fileInputRef = useRef<HTMLInputElement>(null);

  const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10 MB
  const SUPPORTED_FORMATS = ['.txt', '.md', '.pdf'];
  const SUPPORTED_MIME_TYPES = [
    'text/plain',
    'text/markdown',
    'application/pdf',
  ];

  const formatFileSize = (bytes: number): string => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const validateFile = (file: File): string | null => {
    // Check format first (before size check as per requirements)
    const extension = '.' + file.name.split('.').pop()?.toLowerCase();
    const isValidExtension = SUPPORTED_FORMATS.includes(extension);
    const isValidMimeType = SUPPORTED_MIME_TYPES.includes(file.type);

    if (!isValidExtension && !isValidMimeType) {
      return `Unsupported format. Supported formats: ${SUPPORTED_FORMATS.join(', ')}`;
    }

    // Check size after format validation
    if (file.size > MAX_FILE_SIZE) {
      return `File size exceeds 10 MB limit (${formatFileSize(file.size)})`;
    }

    return null;
  };

  const handleFiles = (files: FileList | null) => {
    if (!files || files.length === 0) return;

    setError(null);
    const newFiles: UploadedFile[] = [];
    let hasError = false;

    for (let i = 0; i < files.length; i++) {
      const file = files[i];
      const validationError = validateFile(file);

      if (validationError) {
        setError(validationError);
        hasError = true;
        break;
      }

      newFiles.push({
        name: file.name,
        size: file.size,
        file,
      });
    }

    if (!hasError && newFiles.length > 0) {
      setUploadedFiles((prev) => [...prev, ...newFiles]);
    }
  };

  const handleDragEnter = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(true);
  };

  const handleDragLeave = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
  };

  const handleDragOver = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
  };

  const handleDrop = (e: React.DragEvent) => {
    e.preventDefault();
    e.stopPropagation();
    setIsDragging(false);
    handleFiles(e.dataTransfer.files);
  };

  const handleFileInputChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    handleFiles(e.target.files);
  };

  const handleBrowseClick = () => {
    fileInputRef.current?.click();
  };

  const handleRemoveFile = (index: number) => {
    setUploadedFiles((prev) => prev.filter((_, i) => i !== index));
  };

  const handleUpload = async () => {
    if (uploadedFiles.length === 0) {
      setError('Please select at least one file to upload');
      return;
    }

    setIsUploading(true);
    setError(null);

    try {
      const files = uploadedFiles.map((uf) => uf.file);
      const response = await apiClient.uploadProfile(files);

      setDetectedSections(response.sections);
      setProfileSections(response.sections);

      if (onUploadComplete) {
        onUploadComplete();
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Failed to upload profile');
    } finally {
      setIsUploading(false);
    }
  };

  return (
    <div className="space-y-4">
      <div className="mb-4">
        <h2 className="text-xl font-semibold text-text-primary mb-2">
          Upload Your Profile
        </h2>
        <p className="text-sm text-text-secondary">
          Provide your resume, CV, or career details in PDF, Markdown, or plain text format
        </p>
      </div>

      {/* Drag and drop area */}
      <div
        className={`
          border-2 border-dashed rounded-lg p-8 text-center transition-colors cursor-pointer
          ${
            isDragging
              ? 'border-google-blue bg-blue-50'
              : 'border-border bg-surface hover:border-google-blue hover:bg-blue-50'
          }
        `}
        onDragEnter={handleDragEnter}
        onDragLeave={handleDragLeave}
        onDragOver={handleDragOver}
        onDrop={handleDrop}
        onClick={handleBrowseClick}
      >
        <input
          ref={fileInputRef}
          type="file"
          multiple
          accept={SUPPORTED_FORMATS.join(',')}
          onChange={handleFileInputChange}
          className="hidden"
        />

        <div className="space-y-2">
          <svg
            className="mx-auto h-12 w-12 text-text-secondary"
            stroke="currentColor"
            fill="none"
            viewBox="0 0 48 48"
            aria-hidden="true"
          >
            <path
              d="M28 8H12a4 4 0 00-4 4v20m32-12v8m0 0v8a4 4 0 01-4 4H12a4 4 0 01-4-4v-4m32-4l-3.172-3.172a4 4 0 00-5.656 0L28 28M8 32l9.172-9.172a4 4 0 015.656 0L28 28m0 0l4 4m4-24h8m-4-4v8m-12 4h.02"
              strokeWidth={2}
              strokeLinecap="round"
              strokeLinejoin="round"
            />
          </svg>

          <div className="text-text-primary">
            <span className="font-medium text-google-blue">Click to browse</span>
            {' or drag and drop files here'}
          </div>

          <p className="text-sm text-text-secondary">
            Supported: {SUPPORTED_FORMATS.join(', ')} (max 10 MB)
          </p>
        </div>
      </div>

      {/* Error display */}
      {error && (
        <div className="bg-red-50 border border-google-red rounded-lg p-3">
          <p className="text-sm text-google-red">{error}</p>
        </div>
      )}

      {/* Uploaded files list */}
      {uploadedFiles.length > 0 && (
        <div className="space-y-2">
          <h3 className="text-sm font-medium text-text-primary">
            Uploaded Files:
          </h3>
          <div className="space-y-2">
            {uploadedFiles.map((file, index) => (
              <div
                key={index}
                className="flex items-center justify-between bg-surface border border-border rounded-lg p-3"
              >
                <div className="flex items-center space-x-3 flex-1 min-w-0">
                  <svg
                    className="h-5 w-5 text-text-secondary flex-shrink-0"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z"
                    />
                  </svg>
                  <div className="flex-1 min-w-0">
                    <p className="text-sm font-medium text-text-primary truncate">
                      {file.name}
                    </p>
                    <p className="text-xs text-text-secondary">
                      {formatFileSize(file.size)}
                    </p>
                  </div>
                </div>
                <button
                  onClick={() => handleRemoveFile(index)}
                  className="ml-3 text-text-secondary hover:text-google-red transition-colors"
                  aria-label="Remove file"
                >
                  <svg
                    className="h-5 w-5"
                    fill="none"
                    stroke="currentColor"
                    viewBox="0 0 24 24"
                  >
                    <path
                      strokeLinecap="round"
                      strokeLinejoin="round"
                      strokeWidth={2}
                      d="M6 18L18 6M6 6l12 12"
                    />
                  </svg>
                </button>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Upload button */}
      {uploadedFiles.length > 0 && detectedSections.length === 0 && (
        <button
          onClick={handleUpload}
          disabled={isUploading}
          className="w-full bg-google-blue text-white font-medium py-2 px-4 rounded-lg hover:bg-google-blue-hover transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
        >
          {isUploading ? 'Uploading...' : 'Parse Profile'}
        </button>
      )}

      {/* Detected sections */}
      {detectedSections.length > 0 && (
        <div className="bg-green-50 border border-google-green rounded-lg p-4">
          <h3 className="text-sm font-medium text-text-primary mb-2">
            Detected Sections:
          </h3>
          <div className="flex flex-wrap gap-2">
            {detectedSections.map((section, index) => (
              <span
                key={index}
                className="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium bg-white border border-google-green text-google-green"
              >
                {section}
              </span>
            ))}
          </div>
        </div>
      )}
    </div>
  );
};

export default ProfileUpload;
