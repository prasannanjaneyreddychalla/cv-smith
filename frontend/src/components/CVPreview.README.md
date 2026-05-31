# CVPreview Component

## Overview

The `CVPreview` component displays a structured preview of a generated LaTeX CV, showing section headings and content previews. It handles the CV generation process with progress indication and provides robust error handling, including timeout detection and retry capability.

## Requirements Satisfied

- **Requirement 3.7**: Display rendered preview of LaTeX CV structure (section headings and content outline) before compilation
- **Requirement 6.7**: Display loading indicator during chat refinement and CV generation

## Features

### 1. CV Structure Preview
- Parses LaTeX CV to extract section headings (e.g., `\section{Work Experience}`)
- Displays content preview (first 150 characters) for each section
- Shows numbered sections with visual hierarchy
- Displays total section count

### 2. Generation Progress Indicator
- Animated spinner during generation
- Elapsed time counter (updates every second)
- Progress bar that fills over 60 seconds
- Visual feedback for long-running operations

### 3. Timeout Error Handling
- Detects 60-second timeout errors
- Displays dedicated timeout error UI
- Provides retry button for failed generations
- Distinguishes timeout errors from other errors

### 4. Error Display
- Inline error messages near relevant content
- Different styling for timeout vs. general errors
- Clear error icons and descriptions
- Non-blocking error display

### 5. Empty State
- Friendly message when no CV is generated
- Document icon for visual clarity
- Guidance text for next steps

## Props

```typescript
interface CVPreviewProps {
  onGenerationComplete?: (latex: string, filename: string) => void;
}
```

- `onGenerationComplete`: Optional callback invoked when CV generation succeeds
  - `latex`: The generated LaTeX CV content
  - `filename`: The generated filename (e.g., `company_job-title_2024-01-15.tex`)

## Ref Methods

```typescript
interface CVPreviewHandle {
  generate: (provider: string, modelName: string, apiKey?: string, baseUrl?: string) => Promise<void>;
}
```

- `generate`: Programmatically trigger CV generation
  - `provider`: AI provider ('openai', 'anthropic', 'ollama', 'custom')
  - `modelName`: Model name (e.g., 'gpt-4o', 'claude-3-5-sonnet')
  - `apiKey`: Optional API key for provider authentication
  - `baseUrl`: Optional base URL for custom endpoints

## Usage

### Basic Usage

```tsx
import { CVPreview } from './components/CVPreview';
import { SessionProvider } from './contexts/SessionContext';

function App() {
  const handleComplete = (latex: string, filename: string) => {
    console.log('CV generated:', filename);
  };

  return (
    <SessionProvider>
      <CVPreview onGenerationComplete={handleComplete} />
    </SessionProvider>
  );
}
```

### Programmatic Generation

```tsx
import { useRef } from 'react';
import { CVPreview, CVPreviewHandle } from './components/CVPreview';

function GenerateButton() {
  const cvRef = useRef<CVPreviewHandle>(null);

  const handleClick = async () => {
    await cvRef.current?.generate('openai', 'gpt-4o', 'sk-...');
  };

  return (
    <>
      <button onClick={handleClick}>Generate CV</button>
      <CVPreview ref={cvRef} />
    </>
  );
}
```

## LaTeX Section Parsing

The component uses regex to extract sections from LaTeX:

```regex
\\section\{([^}]+)\}([\s\S]*?)(?=\\section\{|\\end\{document\}|$)
```

This matches:
- Section heading: `\section{Work Experience}`
- Section content: Everything until the next section or document end

Content preview processing:
1. Remove LaTeX commands (`\command{...}`)
2. Remove braces (`{}`)
3. Normalize whitespace
4. Truncate to 150 characters
5. Add ellipsis if truncated

## State Management

The component integrates with `SessionContext` to:
- Store generated LaTeX CV in session state
- Persist CV filename
- Share CV data with other components

## Error Handling

### Timeout Errors (60 seconds)
- Detected by checking error message for "timeout" or "60 second"
- Displays red error box with timeout-specific message
- Shows retry button
- Sets `timeoutError` state to true

### General Errors
- Displays red error box with error message
- Shows error icon
- No retry button (user must fix underlying issue)

### Network Errors
- Caught by try-catch in `handleGenerate`
- Displayed as general errors
- Error message extracted from Error object

## Styling

The component follows the Google Slides-inspired design system:

### Colors
- Background: `bg-white`
- Surface: `bg-surface` (#F8F9FA)
- Border: `border-border` (#DADCE0)
- Accent: `bg-google-blue` (#1A73E8)
- Success: `bg-google-green` (#1E8E3E)
- Error: `bg-google-red` (#D93025)

### Typography
- Heading: `text-xl font-semibold`
- Section heading: `font-semibold`
- Body: `text-sm`
- Secondary text: `text-text-secondary`

### Spacing
- Component padding: `p-6`
- Section spacing: `space-y-4`
- Element margin: `mb-4`, `mt-3`

## Accessibility

- Semantic HTML structure
- ARIA-friendly icons
- Clear visual hierarchy
- Sufficient color contrast
- Keyboard-accessible buttons

## Performance Considerations

- Efficient regex parsing (single pass)
- Debounced elapsed time updates (1 second intervals)
- Cleanup of timers on unmount
- Minimal re-renders (state updates only when necessary)

## Testing

See `CVPreview.test.tsx` for unit tests covering:
- Empty state rendering
- Progress indicator display
- Timeout error handling
- Section parsing
- Callback invocation
- Error display

## Integration with Workflow

The CVPreview component is Step 4 in the 6-step workflow:

1. Job URL Input
2. Profile Upload
3. Model Selection
4. **Generate CV** ← CVPreview component
5. Push to GitHub
6. Chat Refinement

After successful generation, the user proceeds to Step 5 (GitHub push).

## Future Enhancements

Potential improvements:
- PDF preview rendering (requires LaTeX compilation)
- Diff view for comparing versions
- Export to other formats (Word, HTML)
- Section reordering UI
- Inline editing of sections
- Template selection
