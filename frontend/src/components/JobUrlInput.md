# JobUrlInput Component

## Overview
The JobUrlInput component allows users to input a job listing URL and scrape the job description using the backend API. It handles session management, URL validation, and displays scraping results.

## Features

### 1. URL Input and Validation
- Input field for job listing URLs
- Validates HTTP/HTTPS protocol
- Enter key support for quick submission
- Disabled state during scraping

### 2. Session Reset Confirmation
- Detects active sessions via `session.hasActiveJob`
- Shows warning dialog when starting a new job with active session
- Allows user to cancel or proceed with reset
- Clears all session data (job description, CV, chat history) on reset

### 3. Scraping Status
- Loading indicator with spinner during scraping
- Error display for failed scrapes (network errors, timeouts, invalid URLs)
- Success confirmation with job title and company

### 4. Job Description Preview
- Collapsible preview section
- Displays responsibilities (up to 5)
- Displays required qualifications (up to 5)
- Displays preferred qualifications (up to 3)
- Shows count of additional items if truncated

### 5. Workflow Integration
- Updates session context with scraped job description
- Automatically advances to step 2 (Profile Upload) on success
- Uses `setCurrentStep(2)` from SessionContext

## API Integration

Uses `apiClient.scrapeJob(jobUrl)` which returns:
```typescript
interface ScrapeResponse {
  job_description?: JobDescription;
  job_title?: string;
  company?: string;
  error?: string;
  requires_reset?: boolean;
}
```

## Requirements Validated

- **1.1**: Job URL input with validation
- **1.6**: Display scraping status and job description preview
- **10.2**: Session reset confirmation when active session exists
- **10.3**: Clear all session data on reset

## Styling

Follows Google Slides-inspired design:
- Surface background (`bg-surface`)
- Border styling (`border-border`)
- Google Blue accent for primary actions
- Google Red for destructive actions (reset)
- Google Green for success states
- Consistent spacing and typography

## Usage

```tsx
import { JobUrlInput } from './components/JobUrlInput';

function App() {
  return (
    <SessionProvider>
      <JobUrlInput />
    </SessionProvider>
  );
}
```

## Error Handling

- Invalid URL format: "Please enter a valid HTTP or HTTPS URL"
- Empty input: "Please enter a job URL"
- Network errors: Displays error message from API
- Timeout errors: Displays timeout message from backend
- Authentication required: Backend returns specific error message
