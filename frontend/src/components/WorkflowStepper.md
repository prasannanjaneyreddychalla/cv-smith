# WorkflowStepper Component

## Overview

The `WorkflowStepper` component displays a 6-step workflow with visual indicators for active, completed, pending, and error states. It follows Google Slides-inspired design principles with clean, minimal styling using Tailwind CSS.

## Features

- **6 Workflow Steps**: Job URL Input → Profile Upload → Model Selection → CV Generation → GitHub Push → Chat Refinement
- **State Management**: Active, Completed, Error, and Pending states with distinct visual styling
- **Responsive Design**: Adapts labels for different screen sizes (full labels on large screens, short labels on smaller screens)
- **Smooth Transitions**: Color and state transitions with CSS animations
- **Accessibility**: Clear visual hierarchy and semantic HTML structure

## Usage

```tsx
import { WorkflowStepper } from './components/WorkflowStepper';

function MyComponent() {
  return (
    <WorkflowStepper 
      currentStep={3}
      completedSteps={[1, 2]}
      errorSteps={[]}
    />
  );
}
```

## Props

| Prop | Type | Required | Description |
|------|------|----------|-------------|
| `currentStep` | `WorkflowStep` (1-6) | Yes | The currently active step in the workflow |
| `completedSteps` | `WorkflowStep[]` | No | Array of step numbers that have been completed |
| `errorSteps` | `WorkflowStep[]` | No | Array of step numbers that have errors |

## Step States

### 1. Active State
- **Visual**: Blue circle with white number, blue label text
- **Condition**: Step matches `currentStep` prop
- **Purpose**: Shows the user's current position in the workflow

### 2. Completed State
- **Visual**: Green circle with white checkmark icon, gray label text
- **Condition**: Step is in `completedSteps` array
- **Purpose**: Indicates successfully completed steps

### 3. Error State
- **Visual**: Red circle with white X icon, red label text
- **Condition**: Step is in `errorSteps` array
- **Purpose**: Highlights steps with errors that need attention
- **Priority**: Takes precedence over completed state

### 4. Pending State
- **Visual**: White circle with gray number, gray label text
- **Condition**: Step is not active, completed, or in error
- **Purpose**: Shows upcoming steps in the workflow

## Workflow Steps

1. **Job URL Input**: User provides job listing URL for scraping
2. **Profile Upload**: User uploads CV/profile files (PDF, Markdown, or text)
3. **Model Selection**: User selects AI provider and model
4. **CV Generation**: AI generates tailored LaTeX CV
5. **GitHub Push**: CV is pushed to GitHub repository linked to Overleaf
6. **Chat Refinement**: User refines CV through conversational AI interface

## Design System

### Colors (Google Slides-inspired)
- **Active**: `#1A73E8` (Google Blue)
- **Completed**: `#1E8E3E` (Google Green)
- **Error**: `#D93025` (Google Red)
- **Pending**: `#5F6368` (Text Secondary)
- **Border**: `#DADCE0` (Subtle Gray)

### Typography
- **Font**: Google Sans, Roboto, sans-serif
- **Active Label**: 14px, medium weight
- **Other Labels**: 14px, regular weight

### Spacing
- **Circle Size**: 40px × 40px
- **Border Width**: 2px
- **Connector Height**: 2px (0.5 in Tailwind)
- **Vertical Spacing**: 8px between circle and label

## Responsive Behavior

- **Large screens (≥1024px)**: Full step labels displayed
- **Smaller screens (<1024px)**: Short labels displayed
- **Connector spacing**: Adjusts based on screen size (4 units on large, 2 units on small)

## Integration with SessionContext

The component is designed to work with the `SessionContext` to track workflow progress:

```tsx
import { useSession } from './contexts/SessionContext';
import { WorkflowStepper } from './components/WorkflowStepper';

function App() {
  const { session } = useSession();
  
  return (
    <WorkflowStepper 
      currentStep={session.currentStep}
      completedSteps={/* derive from session state */}
    />
  );
}
```

## Requirements Validation

- **Requirement 8.2**: ✅ Displays step-by-step workflow with clearly labeled stages
- **Requirement 8.3**: ✅ Current active step is visually highlighted in workflow navigation

## Examples

### Example 1: Starting the workflow
```tsx
<WorkflowStepper currentStep={1} />
```
All steps are pending except step 1 (active).

### Example 2: Mid-workflow with completed steps
```tsx
<WorkflowStepper 
  currentStep={4}
  completedSteps={[1, 2, 3]}
/>
```
Steps 1-3 show green checkmarks, step 4 is blue (active), steps 5-6 are pending.

### Example 3: Error handling
```tsx
<WorkflowStepper 
  currentStep={2}
  completedSteps={[1]}
  errorSteps={[2]}
/>
```
Step 1 is completed (green), step 2 shows error (red), steps 3-6 are pending.

### Example 4: Final step
```tsx
<WorkflowStepper 
  currentStep={6}
  completedSteps={[1, 2, 3, 4, 5]}
/>
```
Steps 1-5 are completed, step 6 is active (chat refinement).
