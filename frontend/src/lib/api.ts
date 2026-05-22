/**
 * Typed API client — wraps Axios with JWT auth, token refresh, and typed endpoints.
 */
import axios, { AxiosInstance, AxiosRequestConfig } from "axios";

// ─── Types ────────────────────────────────────────────────────────────────────

export interface TokenResponse {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface RegisterRequest {
  email: string;
  password: string;
}

export interface LoginRequest {
  email: string;
  password: string;
}

export interface ResumeData {
  contact: {
    name: string;
    email: string;
    phone: string;
    linkedin: string;
    github: string;
    location: string;
  };
  summary: string;
  skills: string[];
  experience: Array<{
    title: string;
    company: string;
    start_date: string;
    end_date: string;
    bullets: string[];
  }>;
  education: Array<{
    degree: string;
    school: string;
    year: number | null;
    gpa: string;
  }>;
  projects: Array<{
    name: string;
    description: string;
    tech_stack: string[];
  }>;
  certifications: string[];
  total_years_experience: number;
}

export interface Resume {
  id: string;
  name: string;
  status: string;
  created_at: string;
  data: ResumeData | null;
}

export interface JobDescription {
  id: string;
  title: string;
  company: string;
  status: string;
  created_at: string;
  data: Record<string, unknown> | null;
}

export interface DimensionScore {
  score: number;
  weight: number;
  matched_keywords: string[];
  missing_keywords: string[];
  matched_skills: string[];
  missing_skills: string[];
  details: string;
  issues: string[];
}

export interface Recommendation {
  priority: "high" | "medium" | "low";
  category: string;
  title: string;
  description: string;
  action: string;
}

export interface Analysis {
  id: string;
  resume_id: string;
  job_id: string;
  status: string;
  created_at: string;
  score: {
    overall: number;
    grade: string;
    ats_verdict: string;
    dimensions: Record<string, DimensionScore>;
  } | null;
  recommendations: Recommendation[] | null;
}

export interface TaskStatus {
  task_id: string;
  status: "PENDING" | "STARTED" | "SUCCESS" | "FAILURE" | "RETRY";
  result: Record<string, unknown> | null;
  progress: number;
}

// ─── Client ───────────────────────────────────────────────────────────────────

class APIClient {
  private client: AxiosInstance;
  private refreshPromise: Promise<string> | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: process.env.NEXT_PUBLIC_API_URL ?? "http://localhost:8000",
      headers: { "Content-Type": "application/json" },
    });

    // Attach JWT on every request
    this.client.interceptors.request.use((config) => {
      const token = this.getAccessToken();
      if (token) {
        config.headers.Authorization = `Bearer ${token}`;
      }
      return config;
    });

    // Auto-refresh on 401
    this.client.interceptors.response.use(
      (res) => res,
      async (error) => {
        const original = error.config as AxiosRequestConfig & { _retry?: boolean };
        if (error.response?.status === 401 && !original._retry) {
          original._retry = true;
          try {
            const newToken = await this.refreshAccessToken();
            original.headers = {
              ...original.headers,
              Authorization: `Bearer ${newToken}`,
            };
            return this.client(original);
          } catch {
            this.clearTokens();
            window.location.href = "/login";
          }
        }
        return Promise.reject(error);
      }
    );
  }

  // ── Token helpers ──────────────────────────────────────────────────────────

  private getAccessToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("access_token");
  }

  private getRefreshToken(): string | null {
    if (typeof window === "undefined") return null;
    return localStorage.getItem("refresh_token");
  }

  setTokens(access: string, refresh: string): void {
    localStorage.setItem("access_token", access);
    localStorage.setItem("refresh_token", refresh);
  }

  clearTokens(): void {
    localStorage.removeItem("access_token");
    localStorage.removeItem("refresh_token");
  }

  private async refreshAccessToken(): Promise<string> {
    if (this.refreshPromise) return this.refreshPromise;

    this.refreshPromise = (async () => {
      const refreshToken = this.getRefreshToken();
      if (!refreshToken) throw new Error("No refresh token");

      const res = await axios.post(
        `${process.env.NEXT_PUBLIC_API_URL}/api/v1/auth/refresh`,
        { refresh_token: refreshToken }
      );
      const { access_token, refresh_token } = res.data as TokenResponse;
      this.setTokens(access_token, refresh_token);
      return access_token;
    })().finally(() => {
      this.refreshPromise = null;
    });

    return this.refreshPromise;
  }

  // ── Auth ───────────────────────────────────────────────────────────────────

  async register(data: RegisterRequest): Promise<TokenResponse & { id: string; email: string }> {
    const res = await this.client.post("/api/v1/auth/register", data);
    this.setTokens(res.data.access_token, res.data.refresh_token);
    return res.data;
  }

  async login(data: LoginRequest): Promise<TokenResponse> {
    const res = await this.client.post("/api/v1/auth/login", data);
    this.setTokens(res.data.access_token, res.data.refresh_token);
    return res.data;
  }

  logout(): void {
    this.clearTokens();
  }

  // ── Resumes ────────────────────────────────────────────────────────────────

  async uploadResume(file: File, name?: string): Promise<{ resume_id: string; task_id: string }> {
    const form = new FormData();
    form.append("file", file);
    if (name) form.append("name", name);
    const res = await this.client.post("/api/v1/resume/upload", form, {
      headers: { "Content-Type": "multipart/form-data" },
    });
    return res.data;
  }

  async getResume(resumeId: string): Promise<Resume> {
    const res = await this.client.get(`/api/v1/resume/${resumeId}`);
    return res.data;
  }

  async updateResume(resumeId: string, data: ResumeData): Promise<void> {
    await this.client.put(`/api/v1/resume/${resumeId}`, { data });
  }

  async deleteResume(resumeId: string): Promise<void> {
    await this.client.delete(`/api/v1/resume/${resumeId}`);
  }

  async getResumeVersions(resumeId: string): Promise<unknown[]> {
    const res = await this.client.get(`/api/v1/resume/${resumeId}/versions`);
    return res.data;
  }

  async exportResume(resumeId: string, format: "docx" | "pdf", template: string): Promise<Blob> {
    const res = await this.client.post(
      `/api/v1/export/${resumeId}`,
      { format, template },
      { responseType: "blob" }
    );
    return res.data;
  }

  // ── Jobs ───────────────────────────────────────────────────────────────────

  async extractJob(
    sourceType: "url" | "text",
    source: string
  ): Promise<{ job_id: string; task_id: string }> {
    const payload =
      sourceType === "url"
        ? { source_type: "url", url: source }
        : { source_type: "text", text: source };
    const res = await this.client.post("/api/v1/jobs/extract", payload);
    return res.data;
  }

  async getJob(jobId: string): Promise<JobDescription> {
    const res = await this.client.get(`/api/v1/jobs/${jobId}`);
    return res.data;
  }

  async listJobs(): Promise<JobDescription[]> {
    const res = await this.client.get("/api/v1/jobs/");
    return res.data;
  }

  // ── Analysis ───────────────────────────────────────────────────────────────

  async runAnalysis(
    resumeId: string,
    jobId: string
  ): Promise<{ analysis_id: string; task_id: string }> {
    const res = await this.client.post("/api/v1/analysis/run", {
      resume_id: resumeId,
      job_id: jobId,
    });
    return res.data;
  }

  async getAnalysis(analysisId: string): Promise<Analysis> {
    const res = await this.client.get(`/api/v1/analysis/${analysisId}`);
    return res.data;
  }

  // ── Tasks ──────────────────────────────────────────────────────────────────

  async getTaskStatus(taskId: string): Promise<TaskStatus> {
    const res = await this.client.get(`/api/v1/tasks/${taskId}`);
    return res.data;
  }

  // ── Optimize ───────────────────────────────────────────────────────────────

  async enhanceBullet(
    resumeId: string,
    experienceIndex: number,
    bulletIndex: number,
    targetJobId?: string
  ): Promise<{ original: string; enhanced: string; explanation: string }> {
    const res = await this.client.post("/api/v1/optimize/enhance-bullets", {
      resume_id: resumeId,
      experience_index: experienceIndex,
      bullet_index: bulletIndex,
      target_job_id: targetJobId,
    });
    return res.data;
  }

  async generateCoverLetter(
    resumeId: string,
    jobId: string,
    tone: string = "professional"
  ): Promise<{ cover_letter: string; word_count: number }> {
    const res = await this.client.post("/api/v1/optimize/generate-cover-letter", {
      resume_id: resumeId,
      job_id: jobId,
      tone,
    });
    return res.data;
  }

  async generateInterviewQuestions(
    jobId: string,
    questionTypes: string[],
    count: number = 10
  ): Promise<Array<{ question: string; type: string; tip: string }>> {
    const res = await this.client.post("/api/v1/optimize/interview-questions", {
      job_id: jobId,
      question_types: questionTypes,
      count,
    });
    return res.data;
  }
}

export const api = new APIClient();
