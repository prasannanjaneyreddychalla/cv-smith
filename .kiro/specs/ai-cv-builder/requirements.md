# Requirements Document

## Introduction

The AI CV Builder is a web application that helps job seekers generate tailored, ATS-friendly CVs in LaTeX format. The system operates on a single-job-at-a-time model: it accepts a job listing URL, scrapes the job description using the machine's existing Google Chrome session (no separate login required), reads the user's personal background and sample CVs, and uses an AI model to produce a polished, human-toned CV matched to the specific role. When the User starts a new job, all runtime state from the previous job is completely cleared. The generated LaTeX CV is published to Overleaf exclusively via GitHub integration (GitHub repository → Overleaf Git sync). Users can iteratively refine the CV through an AI chat interface. The application supports multiple AI providers and presents a clean, minimal UI inspired by Google Slides aesthetics.

---

## Glossary

- **App**: The AI CV Builder web application.
- **User**: The person using the App to generate a CV.
- **Active_Session**: The single in-memory runtime context holding the current Job_Description, User_Profile, and LaTeX_CV. Only one Active_Session exists at a time.
- **Job_Scraper**: The component responsible for fetching and extracting job description content from a given URL using the machine's system-installed Google Chrome (reusing the existing logged-in browser profile).
- **Job_Description**: The structured text extracted from a job listing URL.
- **User_Profile**: The file(s) provided by the User containing sample CVs, personal stories, skills, and career details.
- **CV_Generator**: The AI-powered component that produces a tailored LaTeX CV from the Job_Description and User_Profile.
- **LaTeX_CV**: The CV output produced in LaTeX format by the CV_Generator.
- **GitHub_Integrator**: The component responsible for committing and pushing the LaTeX_CV to a GitHub repository that is linked to the User's Overleaf project via Overleaf's Git integration.
- **Chat_Interface**: The conversational UI component that allows the User to interact with an AI to refine the CV.
- **AI_Provider**: An external or local AI service used by the CV_Generator and Chat_Interface (OpenAI, Anthropic, Ollama, or OpenAI-compatible local model).
- **Model_Selector**: The UI control that allows the User to choose which AI_Provider and model to use.
- **ATS**: Applicant Tracking System — automated software used by employers to filter CVs.
- **System_Prompt**: The instruction set given to the AI_Provider that governs CV generation behavior.

---

## Requirements

### Requirement 1: Job Listing Scraping

**User Story:** As a User, I want to provide a job listing URL so that the App can automatically extract the job description using my already-logged-in Chrome browser, without any separate authentication step.

#### Acceptance Criteria

1. WHEN the User submits a valid job listing URL, THE Job_Scraper SHALL launch a Chrome browser session using the machine's default Chrome user profile directory so that any existing cookies and login sessions are available to the page.
2. WHEN the page has fully loaded, THE Job_Scraper SHALL extract the job title, company name, responsibilities, required qualifications, and preferred qualifications from the page content.
3. WHEN extraction is complete, THE Job_Scraper SHALL write the extracted Job_Description to the Active_Session runtime file, overwriting any previously stored Job_Description.
4. IF the Job_Scraper encounters a URL that returns a non-200 HTTP status or fails to load within 30 seconds, THEN THE Job_Scraper SHALL display a descriptive error message to the User, halt the scraping process, and leave the existing Active_Session Job_Description unchanged.
5. WHEN the Job_Scraper has loaded a page, THE Job_Scraper SHALL extract all visible text from the page and present it to the User, regardless of whether recognizable job description structure is detected.
6. WHEN the Job_Description has been written to the Active_Session, THE App SHALL display a confirmation to the User with a preview of the extracted content.
7. IF the page requires authentication and the Chrome session does not have a valid login cookie for the page's domain, THEN THE Job_Scraper SHALL display a message informing the User to log in to that site in Chrome first, and SHALL halt the scraping process without modifying the Active_Session.

---

### Requirement 2: User Profile Input

**User Story:** As a User, I want to provide my personal background, sample CVs, and career details so that the AI can tailor the generated CV to my actual experience.

#### Acceptance Criteria

1. THE App SHALL accept one or more User_Profile files in plain text, Markdown, or PDF format via a file upload control.
2. WHEN a User_Profile file is uploaded, THE App SHALL parse and store its contents in memory for use during CV generation.
3. IF a User_Profile file exceeds 10 MB in size, THEN THE App SHALL reject the file and display an error message specifying the size limit.
4. IF a User_Profile file is in an unsupported format, THEN THE App SHALL display a descriptive error message listing the supported formats and SHALL NOT check or report the file size.
5. THE App SHALL allow the User to upload multiple User_Profile files and SHALL combine their contents into a single unified profile context.
6. WHEN at least one User_Profile file has been successfully loaded, THE App SHALL display a summary of the detected sections (e.g., work experience, education, skills) to the User for confirmation.

---

### Requirement 3: AI-Powered CV Generation

**User Story:** As a User, I want the App to generate a tailored, ATS-friendly CV in LaTeX format so that I can apply to a specific job with a high-quality, relevant document.

#### Acceptance Criteria

1. WHEN the User initiates CV generation, THE CV_Generator SHALL send the Job_Description and User_Profile contents to the selected AI_Provider along with the System_Prompt.
2. THE System_Prompt SHALL instruct the AI_Provider to produce output that is: written in a natural, human tone; structured for ATS compatibility; free of tables, graphics, and multi-column layouts that confuse ATS parsers; and formatted using a strict LaTeX template.
3. THE CV_Generator SHALL produce a complete, compilable LaTeX_CV file as its output.
4. WHEN the LaTeX_CV is generated, THE App SHALL save it to a local file with a filename derived from the job title and company name.
5. THE CV_Generator SHALL tailor the CV content by selecting and emphasizing User_Profile experiences and skills that are most relevant to the Job_Description.
6. IF the AI_Provider does not return a complete response within 60 seconds of the request being sent, THEN THE CV_Generator SHALL display a timeout error message and allow the User to retry, regardless of whether a response arrives after the timeout.
7. WHEN generation is complete, THE App SHALL display a rendered preview of the LaTeX_CV structure (section headings and content outline) to the User before compilation.

---

### Requirement 4: LaTeX CV Format and Structure

**User Story:** As a User, I want the generated CV to follow a strict, professional LaTeX format so that it compiles correctly and looks polished.

#### Acceptance Criteria

1. THE CV_Generator SHALL produce LaTeX_CV files that conform to a predefined LaTeX template with sections for: Contact Information, Professional Summary, Work Experience, Education, Skills, and optionally Certifications and Projects.
2. THE LaTeX_CV SHALL use only standard LaTeX packages available in a default TeX Live or MiKTeX installation.
3. THE LaTeX_CV SHALL use a single-column layout to ensure ATS compatibility.
4. WHEN the User has not provided content for an optional section, THE CV_Generator SHALL omit that section from the LaTeX_CV rather than leaving it empty.
5. THE LaTeX_CV SHALL include quantified achievements in the Work Experience section wherever the User_Profile provides measurable data.
6. THE CV_Generator SHALL limit the LaTeX_CV to a maximum of two pages unless the User explicitly requests otherwise.

---

### Requirement 5: Overleaf Integration via GitHub

**User Story:** As a User, I want my generated LaTeX CV to be pushed to a GitHub repository that is linked to my Overleaf project, so that Overleaf automatically reflects the latest version and I can compile it to PDF.

#### Acceptance Criteria

1. THE App SHALL integrate with Overleaf exclusively via a GitHub repository that the User has linked to their Overleaf project using Overleaf's GitHub integration — no browser-automation upload path shall be provided.
2. WHEN the User first configures the GitHub integration, THE GitHub_Integrator SHALL prompt the User for: their GitHub repository URL (the repo linked to their Overleaf project), a GitHub personal access token with `repo` scope, and the target branch name (defaulting to `main`).
3. THE App SHALL persist the GitHub repository URL, branch name, and token name (not the token value) in local storage; the token value itself SHALL be stored only in the local session and cleared on page reload.
4. WHEN the User triggers a push, THE GitHub_Integrator SHALL commit the current LaTeX_CV file to the configured repository and branch, using a commit message of the form `cv: update for {job-title} at {company}`.
5. WHEN the GitHub push completes successfully, THE App SHALL display a confirmation message and a direct link to the Overleaf project URL (if the User has provided it in settings).
6. IF the GitHub push fails for any reason (authentication error, network failure, conflict), THEN THE GitHub_Integrator SHALL display a descriptive error message identifying the failure type and SHALL offer the User the option to download the LaTeX_CV file locally instead.
7. WHEN the User triggers a push, THE GitHub_Integrator SHALL report success only after the remote Git operation completes and the remote ref has been updated — not merely after the local commit is created.
8. AFTER a successful push, THE App SHALL present a feedback prompt asking the User whether the CV requires changes, keeping the Chat_Interface active so the User can request content or style edits.
9. WHEN the User submits feedback or accepts Chat_Interface changes after a push, THE App SHALL update the LaTeX_CV in the Active_Session and automatically trigger a new GitHub push using the same repository, branch, and commit message format, without requiring the User to manually initiate the push again.
10. THE App SHALL allow the User to repeat the review-edit-push cycle as many times as needed until the User explicitly marks the CV as final.

---

### Requirement 6: AI Chat Interface for CV Refinement

**User Story:** As a User, I want to chat with an AI to iteratively refine my CV so that I can adjust content, tone, and formatting without regenerating from scratch.

#### Acceptance Criteria

1. THE Chat_Interface SHALL be accessible from the main application view after a LaTeX_CV has been generated.
2. WHEN the User sends a message in the Chat_Interface, THE App SHALL include the current LaTeX_CV content as context in the request to the AI_Provider.
3. WHEN the AI_Provider returns a revised CV or a specific change, THE Chat_Interface SHALL display the proposed change with a diff view highlighting additions and removals.
4. WHEN the User accepts a proposed change, THE App SHALL update the active LaTeX_CV file directly with the accepted content, without creating backup versions of prior states.
5. THE Chat_Interface SHALL maintain a conversation history for the duration of the session so that the AI_Provider has context from prior messages, and SHALL keep all unaccepted draft changes in memory only.
6. IF the User requests a change that would cause the LaTeX_CV to exceed two pages, THE Chat_Interface SHALL warn the User before applying the change.
7. WHEN the User sends a message, THE Chat_Interface SHALL display a loading indicator until the AI_Provider response is received.

---

### Requirement 7: AI Model Selection

**User Story:** As a User, I want to choose which AI model powers the CV generation and chat so that I can balance cost, privacy, and quality according to my preferences.

#### Acceptance Criteria

1. THE Model_Selector SHALL present the following AI_Provider options: OpenAI (GPT-4o and GPT-4o-mini), Anthropic (Claude 3.5 Sonnet and Claude 3 Haiku), Ollama (locally running models), and a custom OpenAI-compatible API endpoint.
2. WHEN the User selects OpenAI or Anthropic, THE App SHALL prompt the User to enter an API key, which SHALL be stored only in the local session and never persisted to disk.
3. WHEN the User selects Ollama, THE App SHALL auto-detect available models by querying the local Ollama API at `http://localhost:11434` and display them in a dropdown.
4. WHEN the User selects the custom OpenAI-compatible endpoint option, THE App SHALL prompt the User for a base URL and an optional API key, then query `{base_url}/v1/models` to fetch the list of available models and display them in a dropdown; IF the models endpoint is unreachable or returns an empty list, THE App SHALL fall back to a free-text input field so the User can type the model name manually.
5. IF the selected AI_Provider is unreachable at the time of a request, THEN THE App SHALL display a descriptive connectivity error and allow the User to switch to a different AI_Provider.
6. THE Model_Selector SHALL persist the User's AI_Provider choice and non-sensitive configuration (endpoint URL, model name) across browser sessions using local storage.

---

### Requirement 8: User Interface Design

**User Story:** As a User, I want a clean, minimal, and polished UI so that I can focus on the task without visual distraction.

#### Acceptance Criteria

1. THE App SHALL use a color palette of white backgrounds, subtle gray borders and secondary surfaces, and a single accent color for interactive elements, consistent with Google Slides aesthetics.
2. THE App SHALL present a step-by-step workflow with clearly labeled stages: (1) Job URL Input, (2) Profile Upload, (3) Model Selection, (4) Generate CV, (5) Push to GitHub / Overleaf, (6) Chat Refinement.
3. THE App SHALL display the current active step visually highlighted in the workflow navigation so the User always knows their position in the process.
4. THE App SHALL be fully responsive and usable on screen widths from 1024px to 2560px.
5. WHEN an operation is in progress (scraping, generating, uploading), THE App SHALL display a non-blocking progress indicator with a descriptive status message.
6. THE App SHALL use a single, consistent sans-serif typeface throughout the interface.
7. IF an error occurs at any step, THE App SHALL display the error inline near the relevant step rather than as a modal dialog, so the User retains context.

---

### Requirement 9: Local File Management

**User Story:** As a User, I want the App to manage the runtime job and CV files in a predictable location so that I can always find the current output.

#### Acceptance Criteria

1. THE App SHALL store the current Active_Session Job_Description at a fixed path: `./runtime/current_job.json`, overwriting it each time a new job is scraped.
2. THE App SHALL store the current Active_Session LaTeX_CV at a fixed path: `./runtime/current_cv.tex`, overwriting it each time a new CV is generated or a chat change is accepted.
3. THE App SHALL store a permanent copy of each generated LaTeX_CV in `./output/cvs/` using the filename pattern `{company}_{job-title}_{YYYY-MM-DD}.tex` with spaces replaced by hyphens and special characters removed, in addition to the fixed runtime path.
4. WHEN an output file with the same name already exists in `./output/cvs/`, THE App SHALL append a numeric suffix (e.g., `_2`) rather than overwriting the existing file.
5. THE App SHALL NOT display a historical file browser panel — the interface focuses solely on the current Active_Session.

---

### Requirement 10: Single-Job Session Model

**User Story:** As a User, I want to work on one job at a time, and when I start a new job I want all traces of the previous job to be completely cleared, so that there is no risk of mixing up content between applications.

#### Acceptance Criteria

1. THE App SHALL maintain exactly one Active_Session at any time, containing the current Job_Description, User_Profile context, and LaTeX_CV.
2. WHEN the User submits a new job listing URL while an Active_Session already exists, THE App SHALL display a confirmation prompt warning that all current session data (Job_Description, generated CV, and chat history) will be permanently cleared.
3. WHEN the User confirms the reset, THE App SHALL delete the contents of `./runtime/current_job.json` and `./runtime/current_cv.tex`, clear all in-memory session state (Job_Description, User_Profile context, LaTeX_CV, and Chat_Interface history), and reset the UI to Step 1.
4. IF the User cancels the reset prompt, THEN THE App SHALL leave the Active_Session unchanged and return the User to their current position in the workflow.
5. THE App SHALL NOT carry over any Job_Description content, CV content, or chat history from a previous Active_Session into a new one.
6. WHEN the App is first launched and no `./runtime/current_job.json` exists, THE App SHALL start with an empty Active_Session and present Step 1 to the User.

---

### Requirement 11: Persistent Credentials and Configuration

**User Story:** As a User, I want to store my API keys, GitHub token, and other configuration values in a local file so that I never have to re-enter them each time I open the App.

#### Acceptance Criteria

1. THE App SHALL load configuration values (AI provider API keys, GitHub personal access token, GitHub repository URL, branch name, Overleaf project URL, custom OpenAI-compatible endpoint base URL, custom endpoint API key, and last-selected custom model name) from a `.env` file located in the project root directory at startup.
2. WHEN a `.env` file is present and a value for a configuration key is found, THE App SHALL use that value as the default for the corresponding setting, without prompting the User to enter it manually.
3. THE App SHALL document all supported `.env` keys in a `.env.example` file committed to the repository, with placeholder values and inline comments describing each key — the `.env` file itself SHALL be listed in `.gitignore` and never committed.
4. IF a required configuration value is absent from both the `.env` file and the current session, THEN THE App SHALL prompt the User to enter it in the UI and offer to write it to the `.env` file for future use, with the User's explicit confirmation before writing.
5. THE App SHALL also support reading the same configuration keys from environment variables already set in the shell (e.g., via `.bashrc` or `.bash_profile`), with shell environment variables taking precedence over `.env` file values.
6. WHEN the User updates a configuration value in the App's settings panel, THE App SHALL offer the option to persist the new value back to the `.env` file, overwriting the previous value for that key only.
7. THE App SHALL NEVER log, display in the UI, or transmit to any external service the raw values of API keys or the GitHub personal access token — these values SHALL only be used in outbound API request headers.

---

### Requirement 12: LangChain Orchestration

**User Story:** As a User, I want the entire CV generation workflow to be orchestrated by LangChain so that each step is a well-defined, composable unit that can be inspected, retried, and extended without rewriting the app logic.

#### Acceptance Criteria

1. THE App SHALL implement the end-to-end workflow (job URL input → scraping → profile parsing → CV generation → GitHub push → review-edit-push loop) as a LangChain pipeline, with each major step represented as a discrete LangChain component (chain, runnable, or tool).
2. THE LangChain pipeline SHALL manage state passing between steps — the output of the Job_Scraper step SHALL be automatically available as input to the CV_Generator step without manual wiring in application code.
3. THE CV_Generator and Chat_Interface SHALL use LangChain's model abstraction layer (e.g., `ChatOpenAI`, `ChatAnthropic`, `ChatOllama`) so that switching AI_Provider requires only a configuration change, not a code change.
4. THE Chat_Interface SHALL use LangChain's memory or message history primitives to maintain conversation context across turns within the Active_Session.
5. WHEN a step in the LangChain pipeline fails, THE pipeline SHALL surface the error with the step name and reason, and SHALL allow the User to retry that specific step without restarting the entire pipeline.
6. THE LangChain pipeline SHALL be the single source of truth for workflow state — the UI SHALL reflect pipeline state, not maintain its own parallel state machine.

---

### Requirement 13: LangSmith Observability

**User Story:** As a User, I want every action the App takes — from receiving a job URL to the final GitHub push — to be traced and logged in LangSmith, so that I can inspect, debug, and replay any run.

#### Acceptance Criteria

1. THE App SHALL enable LangSmith tracing for all LangChain pipeline runs by reading `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`, and `LANGCHAIN_PROJECT` from the `.env` file or shell environment at startup.
2. WHEN LangSmith tracing is enabled, EVERY pipeline run (from job URL submission to final push) SHALL be captured as a single top-level LangSmith trace, with each pipeline step (scrape, parse, generate, push, chat turn) recorded as a child span within that trace.
3. THE LangSmith trace for each run SHALL include: the job URL, the AI_Provider and model name used, the number of chat refinement turns, the number of GitHub pushes made, and the final LaTeX_CV content.
4. IF `LANGCHAIN_TRACING_V2` is not set or is set to `false`, THE App SHALL run normally without tracing and SHALL NOT display any tracing-related errors or warnings to the User.
5. THE App SHALL add `LANGCHAIN_TRACING_V2`, `LANGCHAIN_API_KEY`, `LANGCHAIN_PROJECT`, and `LANGCHAIN_ENDPOINT` (optional, for self-hosted LangSmith) to the `.env.example` file with descriptive comments.
6. THE App SHALL NEVER include User_Profile file contents or raw API key values in LangSmith trace payloads — these SHALL be redacted before the trace is submitted.
