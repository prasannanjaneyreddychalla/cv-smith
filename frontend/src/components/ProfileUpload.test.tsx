/**
 * Unit tests for ProfileUpload component
 */

import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, fireEvent, waitFor } from '@testing-library/react';
import ProfileUpload from './ProfileUpload';
import { SessionProvider } from '../contexts/SessionContext';
import * as apiClient from '../api/client';

// Mock the API client
vi.mock('../api/client', () => ({
  apiClient: {
    uploadProfile: vi.fn(),
    getSession: vi.fn(),
    resetSession: vi.fn(),
  },
}));

const renderWithSession = (component: React.ReactElement) => {
  return render(<SessionProvider>{component}</SessionProvider>);
};

describe('ProfileUpload', () => {
  beforeEach(() => {
    vi.clearAllMocks();
    (apiClient.apiClient.getSession as any).mockResolvedValue({
      session_id: 'test-session',
      has_job: false,
      has_profile: false,
      has_cv: false,
      chat_history_length: 0,
    });
  });

  it('renders upload area with correct text', () => {
    renderWithSession(<ProfileUpload />);

    expect(screen.getByText('Upload Your Profile')).toBeInTheDocument();
    expect(screen.getByText(/Click to browse/)).toBeInTheDocument();
    expect(screen.getByText(/Supported: .txt, .md, .pdf/)).toBeInTheDocument();
  });

  it('validates file format before size', () => {
    renderWithSession(<ProfileUpload />);

    const file = new File(['content'], 'test.exe', { type: 'application/x-msdownload' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText(/Unsupported format/)).toBeInTheDocument();
  });

  it('validates file size after format', () => {
    renderWithSession(<ProfileUpload />);

    // Create a file larger than 10 MB
    const largeContent = new Array(11 * 1024 * 1024).fill('a').join('');
    const file = new File([largeContent], 'test.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText(/File size exceeds 10 MB limit/)).toBeInTheDocument();
  });

  it('accepts valid files and displays them', () => {
    renderWithSession(<ProfileUpload />);

    const file = new File(['content'], 'resume.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText('resume.pdf')).toBeInTheDocument();
    expect(screen.getByText(/B/)).toBeInTheDocument(); // File size
  });

  it('allows removing uploaded files', () => {
    renderWithSession(<ProfileUpload />);

    const file = new File(['content'], 'resume.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });
    expect(screen.getByText('resume.pdf')).toBeInTheDocument();

    const removeButton = screen.getByLabelText('Remove file');
    fireEvent.click(removeButton);

    expect(screen.queryByText('resume.pdf')).not.toBeInTheDocument();
  });

  it('uploads files and displays detected sections', async () => {
    (apiClient.apiClient.uploadProfile as any).mockResolvedValue({
      success: true,
      sections: ['Work Experience', 'Education', 'Skills'],
      file_count: 1,
    });

    renderWithSession(<ProfileUpload />);

    const file = new File(['content'], 'resume.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    const uploadButton = screen.getByText('Parse Profile');
    fireEvent.click(uploadButton);

    await waitFor(() => {
      expect(screen.getByText('Detected Sections:')).toBeInTheDocument();
      expect(screen.getByText('Work Experience')).toBeInTheDocument();
      expect(screen.getByText('Education')).toBeInTheDocument();
      expect(screen.getByText('Skills')).toBeInTheDocument();
    });
  });

  it('displays error when upload fails', async () => {
    (apiClient.apiClient.uploadProfile as any).mockRejectedValue(
      new Error('Network error')
    );

    renderWithSession(<ProfileUpload />);

    const file = new File(['content'], 'resume.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    const uploadButton = screen.getByText('Parse Profile');
    fireEvent.click(uploadButton);

    await waitFor(() => {
      expect(screen.getByText('Network error')).toBeInTheDocument();
    });
  });

  it('calls onUploadComplete callback after successful upload', async () => {
    const onUploadComplete = vi.fn();
    (apiClient.apiClient.uploadProfile as any).mockResolvedValue({
      success: true,
      sections: ['Work Experience'],
      file_count: 1,
    });

    renderWithSession(<ProfileUpload onUploadComplete={onUploadComplete} />);

    const file = new File(['content'], 'resume.pdf', { type: 'application/pdf' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    const uploadButton = screen.getByText('Parse Profile');
    fireEvent.click(uploadButton);

    await waitFor(() => {
      expect(onUploadComplete).toHaveBeenCalledTimes(1);
    });
  });

  it('supports multiple file uploads', () => {
    renderWithSession(<ProfileUpload />);

    const file1 = new File(['content1'], 'resume.pdf', { type: 'application/pdf' });
    const file2 = new File(['content2'], 'cover.md', { type: 'text/markdown' });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file1, file2] } });

    expect(screen.getByText('resume.pdf')).toBeInTheDocument();
    expect(screen.getByText('cover.md')).toBeInTheDocument();
  });

  it('formats file sizes correctly', () => {
    renderWithSession(<ProfileUpload />);

    const file = new File([new Array(2 * 1024 * 1024).fill('a').join('')], 'large.pdf', {
      type: 'application/pdf',
    });
    const input = screen.getByRole('button', { hidden: true }) as HTMLInputElement;

    fireEvent.change(input, { target: { files: [file] } });

    expect(screen.getByText(/MB/)).toBeInTheDocument();
  });
});
