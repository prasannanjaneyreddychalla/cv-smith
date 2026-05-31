/**
 * API client for AI CV Builder backend
 */

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export interface JobDescription {
  title: string;
  company: string;
  responsibilities: string[];
  required_qualifications: string[];
  preferred_qualifications: string[];
  raw_text: string;
  scraped_at: string;
}

export interface ScrapeResponse {
  job_description?: JobDescription;
  job_title?: string;
  company?: string;
  error?: string;
  requires_reset?: boolean;
}

export interface ProfileUploadResponse {
  success: boolean;
  sections: string[];
  file_count: number;
}

export interface GenerateRequest {
  provider: string;
  model_name: string;
  api_key?: string;
  base_url?: string;
}

export interface GenerateResponse {
  latex_cv?: any;
  cv_filename?: string;
  error?: string;
}

export interface ChatRequest {
  message: string;
  provider: string;
  model_name: string;
  api_key?: string;
  base_url?: string;
}

export interface ChatResponse {
  response: string;
  has_changes: boolean;
  new_latex?: string;
  error?: string;
}

export interface PushResponse {
  success: boolean;
  commit_sha?: string;
  commit_message?: string;
  overleaf_url?: string;
  error?: string;
}

export interface SessionResponse {
  session_id: string;
  has_job: boolean;
  has_profile: boolean;
  has_cv: boolean;
  chat_history_length: number;
}

class APIClient {
  private baseURL: string;

  constructor(baseURL: string = API_BASE_URL) {
    this.baseURL = baseURL;
  }

  private async request<T>(
    endpoint: string,
    options: RequestInit = {}
  ): Promise<T> {
    const url = `${this.baseURL}${endpoint}`;
    const response = await fetch(url, {
      ...options,
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }

    return response.json();
  }

  async scrapeJob(jobUrl: string): Promise<ScrapeResponse> {
    return this.request<ScrapeResponse>('/api/scrape', {
      method: 'POST',
      body: JSON.stringify({ job_url: jobUrl }),
    });
  }

  async resetSession(): Promise<{ success: boolean }> {
    return this.request('/api/reset', { method: 'POST' });
  }

  async uploadProfile(files: File[]): Promise<ProfileUploadResponse> {
    const formData = new FormData();
    files.forEach((file) => formData.append('files', file));

    const response = await fetch(`${this.baseURL}/api/profile/upload`, {
      method: 'POST',
      body: formData,
    });

    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    return response.json();
  }

  async generateCV(request: GenerateRequest): Promise<GenerateResponse> {
    return this.request<GenerateResponse>('/api/generate', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  async pushToGitHub(): Promise<PushResponse> {
    return this.request<PushResponse>('/api/push', { method: 'POST' });
  }

  async chatRefine(request: ChatRequest): Promise<ChatResponse> {
    return this.request<ChatResponse>('/api/chat', {
      method: 'POST',
      body: JSON.stringify(request),
    });
  }

  async acceptChanges(newLatex: string): Promise<{ success: boolean }> {
    return this.request('/api/accept-changes', {
      method: 'POST',
      body: JSON.stringify({ new_latex: newLatex }),
    });
  }

  async getModels(provider: string, baseUrl?: string, apiKey?: string): Promise<string[]> {
    const params = new URLSearchParams();
    if (baseUrl) params.append('base_url', baseUrl);
    if (apiKey) params.append('api_key', apiKey);
    
    const query = params.toString() ? `?${params.toString()}` : '';
    const response = await this.request<{ models: string[] }>(`/api/models/${provider}${query}`);
    return response.models;
  }

  async getSession(): Promise<SessionResponse> {
    return this.request<SessionResponse>('/api/session');
  }

  async getConfig(): Promise<any> {
    return this.request('/api/config');
  }
}

export const apiClient = new APIClient();
