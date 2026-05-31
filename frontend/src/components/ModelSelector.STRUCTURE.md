# ModelSelector Component Structure

## Visual Layout

```
┌─────────────────────────────────────────────────────────────┐
│ Select AI Model                                             │
├─────────────────────────────────────────────────────────────┤
│                                                             │
│ Provider                                                    │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ [OpenAI ▼]                                              │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ Model                                                       │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ [gpt-4o ▼]                                              │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ API Key                                                     │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ [••••••••••••••••]                                      │ │
│ └─────────────────────────────────────────────────────────┘ │
│ ☐ Save to .env file                                        │
│ Stored in session only unless saved to .env                │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │              [Test Connection]                          │ │
│ └─────────────────────────────────────────────────────────┘ │
│                                                             │
│ ┌─────────────────────────────────────────────────────────┐ │
│ │ ✓ Connected successfully                                │ │
│ └─────────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────────┘
```

## Component Hierarchy

```
ModelSelector
├── Provider Dropdown
│   ├── OpenAI
│   ├── Anthropic
│   ├── Ollama
│   └── Custom
│
├── Model Selection (Dynamic)
│   ├── Dropdown (when models available)
│   └── Text Input (fallback for custom)
│
├── Configuration Fields (Conditional)
│   ├── Base URL (Custom provider only)
│   ├── API Key (OpenAI, Anthropic, Custom optional)
│   └── Save to .env checkbox
│
├── Connection Test Button
│   ├── Loading State
│   └── Disabled State
│
└── Status Display (Conditional)
    ├── Success Message
    ├── Error Message
    └── Loading Indicator
```

## State Flow

```
User Action          →  State Change           →  UI Update
─────────────────────────────────────────────────────────────
Select Provider      →  provider = 'openai'    →  Show API key field
                     →  loadModels()           →  Populate model dropdown

Select Model         →  selectedModel = 'gpt-4o' → Enable test button

Enter API Key        →  apiKey = '...'         →  Enable test button

Click Test           →  isTesting = true       →  Show loading spinner
                     →  testConnection()       →  Disable button

Connection Success   →  connectionStatus =     →  Show success message
                        'success'              →  Call onModelSelect()

Connection Failure   →  connectionStatus =     →  Show error message
                        'error'                →  Keep button enabled
                     →  errorMessage = '...'
```

## Provider-Specific UI States

### OpenAI / Anthropic
```
┌─────────────────────────────────────┐
│ Provider: [OpenAI ▼]                │
│ Model:    [gpt-4o ▼]                │
│ API Key:  [••••••••]                │
│           ☐ Save to .env            │
│ [Test Connection]                   │
└─────────────────────────────────────┘
```

### Ollama
```
┌─────────────────────────────────────┐
│ Provider: [Ollama ▼]                │
│ Model:    [llama2 ▼]                │
│           (auto-detected)           │
│ [Test Connection]                   │
└─────────────────────────────────────┘
```

### Custom (Discovery Success)
```
┌─────────────────────────────────────┐
│ Provider: [Custom ▼]                │
│ Base URL: [https://api.example.com] │
│ Model:    [custom-model ▼]          │
│           (auto-detected)           │
│ API Key:  [••••••••] (optional)     │
│ [Test Connection]                   │
└─────────────────────────────────────┘
```

### Custom (Discovery Failed)
```
┌─────────────────────────────────────┐
│ Provider: [Custom ▼]                │
│ Base URL: [https://api.example.com] │
│ Model:    [Enter model name...]     │
│           (manual input)            │
│ API Key:  [••••••••] (optional)     │
│ [Test Connection]                   │
└─────────────────────────────────────┘
```

## Loading States

### Loading Models
```
┌─────────────────────────────────────┐
│ Model: ⟳ Loading models...          │
└─────────────────────────────────────┘
```

### Testing Connection
```
┌─────────────────────────────────────┐
│ [⟳ Testing Connection...]           │
└─────────────────────────────────────┘
```

## Status Messages

### Success
```
┌─────────────────────────────────────┐
│ ✓ Connected successfully            │
└─────────────────────────────────────┘
```

### Error
```
┌─────────────────────────────────────┐
│ ✗ Failed to connect to Ollama.      │
│   Is it running at localhost:11434? │
└─────────────────────────────────────┘
```

## Interaction Flow

1. **Initial Load**
   - Component mounts
   - Loads config from backend
   - Pre-populates saved values
   - Loads models for default provider

2. **Provider Change**
   - User selects new provider
   - Clears previous model selection
   - Loads models for new provider
   - Shows/hides provider-specific fields

3. **Model Selection**
   - User selects model from dropdown
   - OR enters model name manually
   - Enables test button

4. **Connection Test**
   - User clicks test button
   - Shows loading state
   - Validates configuration
   - Calls API to verify connection
   - Shows success/error message
   - Calls onModelSelect on success

5. **Configuration Save**
   - User checks "Save to .env"
   - Configuration persisted on test success
   - Available on next session

## Responsive Behavior

- **Desktop (>1024px)**: Full width within container
- **Tablet (768-1024px)**: Stacked layout, full width inputs
- **Mobile (<768px)**: Not primary target (app requires 1024px minimum)

## Accessibility Features

- ✅ All inputs have labels
- ✅ Focus indicators on all interactive elements
- ✅ Disabled states clearly indicated
- ✅ Loading states announced
- ✅ Error messages associated with inputs
- ✅ Keyboard navigation support
- ✅ Screen reader friendly

## Color Coding

- **Primary Action**: Google Blue (#1A73E8)
- **Success**: Google Green (#1E8E3E)
- **Error**: Google Red (#D93025)
- **Neutral**: Gray (#5F6368)
- **Background**: White (#FFFFFF)
- **Surface**: Light Gray (#F8F9FA)
- **Border**: Subtle Gray (#DADCE0)
