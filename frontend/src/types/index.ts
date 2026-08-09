export interface User {
  id: number
  name: string
  email: string
  created_at: string
}

export interface ParsedPersonalInfo {
  name: string | null
  email: string | null
  phone: string | null
  linkedin: string | null
  github: string | null
  location: string | null
}

export interface ParsedResumeData {
  personal_info: ParsedPersonalInfo
  education: { degree: string; institution: string | null; graduation_year: string | null; score: string | null }[]
  skills: Record<string, string[]>
  experience: { title: string; company: string | null; duration: string | null; responsibilities: string[] }[]
  projects: { name: string; description: string }[]
  certifications: string[]
}

export interface Resume {
  id: number
  filename: string
  parsed_data: ParsedResumeData
  created_at: string
}

export interface Job {
  id: number
  title: string
  company: string | null
  description: string
  created_at: string
}

export interface PartialSkill {
  skill: string
  level: string
}

export interface RecommendedRole {
  role: string
  match_percentage: number
  matched_skills: string[]
  reason: string
}

export interface Analysis {
  id: number
  resume_id: number
  job_id: number
  overall_score: number
  ats_score: number
  skill_score: number
  experience_score: number
  education_score: number
  keyword_score: number
  project_score: number
  certification_score: number
  matched_skills: string[]
  missing_skills: string[]
  partial_skills: PartialSkill[]
  ats_problems: string[]
  suggestions: Record<string, string[]>
  recommended_roles: RecommendedRole[]
  created_at: string
}

export interface AnalysisSummary {
  id: number
  resume_id: number
  job_id: number
  overall_score: number
  ats_score: number
  created_at: string
}

export interface InterviewQuestion {
  id: number
  question: string
  category: string
  difficulty: string
  why_asked: string | null
  key_points: string[]
  answer: string | null
  evaluation: {
    score: number
    relevance: number
    completeness: number
    clarity: number
    strengths: string[]
    improvements: string[]
  } | null
}

export interface InterviewSession {
  id: number
  analysis_id: number
  score: number | null
  questions: InterviewQuestion[]
}

export interface DashboardStats {
  total_analyses: number
  average_match_score: number
  most_common_missing_skill: string | null
  recommended_role: string | null
  recent_analyses: {
    analysis_id: number
    job_title: string
    company: string | null
    match_score: number
    ats_score: number
    date: string
  }[]
  score_trend: { date: string; score: number }[]
}
