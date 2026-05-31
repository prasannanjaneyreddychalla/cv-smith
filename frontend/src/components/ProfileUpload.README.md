# ProfileUpload Component

## Overview

The `ProfileUpload` component provides a drag-and-drop file upload interface for users to upload their profile documents (resumes, CVs, career details) in PDF, Markdown, or plain text format. It validates file formats and sizes, displays uploaded files with size information, and shows detected sections after parsing.

## Features

- **Drag-and-drop support**: Users can drag files directly onto the upload area
- **Click-to-browse fallback**: Traditional file picker for users who prefer clicking
- **File validation**: 
  - Format validation (PDF, Markdown, plain text) performed **before** size check
  - Size validation (10 MB limit) performed **after** format check
- **Multiple file support**: Users can upload multiple files that are combined into a unified profile
- **File management**: Users can remove files before uploading
- **Visual feedback**: 
  - Drag state highlighting
  - Upload progress indicator
  - Error messages displayed inline
  - Success state with detected sections
- **Accessibility**: Proper ARIA labels and keyboard navigation support

## Requirements Satisfied

- **2.1**: Accepts User_Profile files in plain text, Markdown, or PDF format via file upload control
- **2.3**: Rejects files exceeding 10 MB with descriptive error message
- **2.4**: Displays error for unsupported formats (checked before size validation)
- **2.6**: Displays summary of detected sections after successful upload
- **8.7**: Displays errors inline near the relevant component

## Props

```typescript
interface ProfileUploadProps {
  onUploadComplete?: () => void;  // Optional callback fired after successful upload
}
```

## Usage

### Basic Usage

```tsx
import ProfileUpload from './components/ProfileUpload';
import { SessionProvider } from './contexts/SessionContext';

function App() {
  return (
    <SessionProvider>
      <ProfileUpload />
    </SessionProvider>
  );
}
```

### With Callback

```tsx
import ProfileUpload from './components/ProfileUpload';
import { SessionProvider } from './contexts/SessionContext';

function App() {
  const handleUploadComplete = () => {
    console.log('Profile uploaded successfully');
    // Navigate to next step, update UI state, etc.
  };

  return (
    <SessionProvider>
      <ProfileUpload onUploadComplete={handleUploadComplete} />
    </SessionProvider>
  );
}
```

## File Validation

### Supported Formats

- Plain text: `.txt`
- Markdown: `.md`
- PDF: `.pdf`

### Validation Order

1. **Format validation** (first): Checks file extension and MIME type
2. **Size validation** (second): Checks file size against 10 MB limit

This order ensures that format errors are reported before size errors, as specified in Requirement 2.4.

### Error Messages

- **Unsupported format**: "Unsupported format. Supported formats: .txt, .md, .pdf"
- **File too large**: "File size exceeds 10 MB limit (X.X MB)"
- **Upload failure**: Displays the error message from the API

## API Integration

The component uses the `apiClient.uploadProfile()` method from `frontend/src/api/client.ts`:

```typescript
const response = await apiClient.uploadProfile(files);
// response: { success: boolean, sections: string[], file_count: number }
```

## State Management

The component integrates with the `SessionContext` to update the global session state:

```typescript
const { setProfileSections } = useSession();

// After successful upload:
setProfileSections(response.sections);
```

## Styling

The component uses Tailwind CSS with the Google Slides-inspired color palette:

- **Primary accent**: `google-blue` (#1A73E8)
- **Success**: `google-green` (#1E8E3E)
- **Error**: `google-red` (#D93025)
- **Surface**: `surface` (#F8F9FA)
- **Border**: `border` (#DADCE0)
- **Text**: `text-primary` (#202124), `text-secondary` (#5F6368)

## Component Structure

```
ProfileUpload
├── Header (title and description)
├── Drag-and-drop area
│   ├── File input (hidden)
│   ├── Upload icon
│   └── Instructions
├── Error display (conditional)
├── Uploaded files list (conditional)
│   └── File items with remove buttons
├── Upload button (conditional)
└── Detected sections (conditional)
```

## Accessibility

- File input is properly labeled with `aria-label`
- Remove buttons have `aria-label="Remove file"`
- Visual feedback for drag state
- Keyboard navigation support
- Color contrast meets WCAG AA standards

## Testing

See `ProfileUpload.test.tsx` for comprehensive unit tests covering:

- Rendering and display
- File format validation
- File size validation
- Multiple file uploads
- File removal
- Upload success and error handling
- Callback invocation
- File size formatting

## Future Enhancements

- Progress bar for large file uploads
- Preview of file contents before upload
- Drag-and-drop reordering of files
- Batch upload with individual file status
- Support for additional file formats (DOCX, RTF)
