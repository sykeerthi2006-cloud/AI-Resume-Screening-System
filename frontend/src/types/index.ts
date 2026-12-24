export interface User {
  id: number;
  email: string;
  full_name: string;
  title?: string;
  company_name?: string;
  company_industry?: string;
  department?: string;
  location?: string;
  phone?: string;
  bio?: string;
  default_weights: Record<string, number>;
  default_thresholds: Record<string, number>;
  created_at: string;
}

export interface Job {
  id: number;
  title: string;
  company_name: string;
  department?: string;
  location?: string;
  employment_type?: string;
  min_experience_years: number;
  min_education?: string;
  required_skills: string[];
  preferred_skills: string[];
  soft_skills: string[];
  certifications: string[];
  tools_and_technologies: string[];
  responsibilities?: string;
  description: string;
  extracted_requirements: Record<string, any>;
  scoring_weights: Record<string, number>;
  is_active: boolean;
  resume_count: number;
  screened_count: number;
  shortlisted_count: number;
  avg_score: number;
  created_at: string;
  updated_at: string;
}

export interface CandidateRow {
  rank?: number;
  id: number;
  job_id: number;
  job_title: string;
  company_name: string;
  resume_id: number;
  filename: string;
  full_name: string;
  name_unavailable: boolean;
  email?: string;
  phone?: string;
  location?: string;
  headline?: string;
  total_experience_years: number;
  education_summary: string;
  status: string;
  is_shortlisted: boolean;
  overall_score: number;
  category: string;
  technical_skills_score: number;
  experience_score: number;
  education_score: number;
  projects_score: number;
  certifications_score: number;
  semantic_similarity_score: number;
  mandatory_coverage?: number | null;
  matched_skills: string[];
  partial_skills: string[];
  missing_required_skills: string[];
  additional_skills: string[];
  screened_at: string;
}

export interface CandidateProfile {
  id: number;
  resume_id: number;
  filename: string;
  file_type: string;
  extraction_method: string;
  raw_text: string;
  job?: {
    id: number;
    title: string;
    company_name: string;
    required_skills: string[];
    preferred_skills: string[];
    min_experience_years: number;
    min_education: string;
  } | null;
  full_name: string;
  name_unavailable: boolean;
  email?: string;
  phone?: string;
  location?: string;
  linkedin_url?: string;
  github_url?: string;
  portfolio_url?: string;
  headline?: string;
  current_designation?: string;
  summary?: string;
  total_experience_years: number;
  status: string;
  is_shortlisted: boolean;
  skills: { id: number; skill_name: string; category: string; evidence: string }[];
  education: {
    id: number;
    degree?: string;
    specialization?: string;
    institution?: string;
    graduation_year?: string;
    evidence?: string;
  }[];
  experience: {
    id: number;
    title?: string;
    company?: string;
    start_date?: string;
    end_date?: string;
    duration_months?: number;
    description?: string;
    evidence?: string;
  }[];
  certifications: { id: number; title: string; description: string }[];
  projects: { title: string; description: string }[];
  internships: { title: string; description: string }[];
  achievements: { title: string; description: string }[];
  publications: { title: string; description: string }[];
  screening?: {
    overall_score: number;
    category: string;
    technical_skills_score: number;
    experience_score: number;
    education_score: number;
    projects_score: number;
    certifications_score: number;
    semantic_similarity_score: number;
    mandatory_coverage?: number | null;
    cosine_similarity_raw: number;
    matched_skills: string[];
    partial_skills: string[];
    missing_required_skills: string[];
    missing_preferred_skills: string[];
    additional_skills: string[];
    strengths: string[];
    areas_to_evaluate: string[];
    evidence: { requirement: string; type: string; importance: string; snippet: string }[];
    explanation: string;
    weights_used: Record<string, number>;
    screened_at: string;
  } | null;
  notes: { id: number; content: string; note_type: string; created_at: string }[];
}

export interface NotificationItem {
  id: number;
  title: string;
  message: string;
  level: string;
  link: string;
  is_read: boolean;
  created_at: string;
}

export interface ReportItem {
  id: number;
  job_id?: number;
  job_title: string;
  title: string;
  report_format: 'pdf' | 'csv';
  file_size: number;
  candidate_count: number;
  created_at: string;
}
