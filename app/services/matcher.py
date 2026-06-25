# app/services/matcher.py
"""
ATS Matching Service
Implements TF-IDF vectorization and cosine similarity for candidate ranking
"""

from datetime import datetime

import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from app.services.csv_handler import delete_from_csv, get_next_id, read_csv, write_csv
from app.services.nlp_processor import NLPProcessor


class ATSMatcher:
    """ATS-style resume matching and ranking system"""

    def __init__(self):
        self.nlp_processor = NLPProcessor()
        self.vectorizer = TfidfVectorizer(max_features=1000)

    def preprocess_job_description(self, job_desc):
        """Preprocess job description for matching"""
        combined_text = f"{job_desc}"
        return self.nlp_processor.preprocess_text(combined_text)

    def preprocess_resume(self, resume_data):
        """Preprocess resume for matching"""
        combined_text = f"{resume_data.get('skills', '')} {resume_data.get('education', '')} {resume_data.get('experience', '')}"
        return self.nlp_processor.preprocess_text(combined_text)

    def calculate_similarity(self, job_text, resume_texts):
        """Calculate TF-IDF cosine similarity between job and resumes"""
        try:
            if not resume_texts:
                return []

            all_texts = [job_text] + resume_texts
            tfidf_matrix = self.vectorizer.fit_transform(all_texts)

            job_vector = tfidf_matrix[0:1]
            resume_vectors = tfidf_matrix[1:]

            similarities = cosine_similarity(job_vector, resume_vectors)

            return similarities[0]
        except Exception as e:
            print(f"Error calculating similarity: {e}")
            return [0] * len(resume_texts)

    def get_recommendation(self, match_percentage):
        """Generate recommendation based on match percentage"""
        if match_percentage >= 80:
            return "Excellent Match"
        elif match_percentage >= 65:
            return "Good Match"
        elif match_percentage >= 50:
            return "Average Match"
        else:
            return "Low Match"

    def match_resumes_to_job(self, job_id, ranked_by=None):
        """Match all resumes to a specific job - FIXED to prevent duplicates"""
        jobs_df = read_csv("datasets/jobs.csv")
        resumes_df = read_csv("datasets/resumes.csv")
        rankings_df = read_csv("datasets/rankings.csv")

        if jobs_df.empty or resumes_df.empty:
            return []

        job = jobs_df[jobs_df["job_id"] == job_id]
        if job.empty:
            return []

        job = job.iloc[0]
        job_text = self.preprocess_job_description(str(job["job_description"]))

        # DELETE OLD RANKINGS FOR THIS JOB before creating new ones
        if not rankings_df.empty:
            old_rankings = rankings_df[rankings_df["job_id"] == job_id]
            if not old_rankings.empty:
                # Remove old rankings for this job
                rankings_df = rankings_df[rankings_df["job_id"] != job_id]
                rankings_df.to_csv("datasets/rankings.csv", index=False)
                print(f"✅ Removed {len(old_rankings)} old rankings for job #{job_id}")

        # Preprocess all resumes
        resume_texts = []
        for _, resume in resumes_df.iterrows():
            processed_text = self.preprocess_resume(resume)
            resume_texts.append(processed_text)

        # Calculate similarities
        similarities = self.calculate_similarity(job_text, resume_texts)

        # Create NEW ranking results
        rankings = []
        for idx, (_, resume) in enumerate(resumes_df.iterrows()):
            if idx < len(similarities):
                match_percentage = round(similarities[idx] * 100, 2)
                recommendation = self.get_recommendation(match_percentage)

                ranking_data = {
                    "ranking_id": get_next_id("datasets/rankings.csv", "ranking_id"),
                    "candidate_name": str(resume["candidate_name"]),
                    "candidate_email": str(resume.get("email", "N/A")),
                    "job_id": job_id,
                    "job_title": str(job["job_title"]),
                    "match_percentage": match_percentage,
                    "recommendation": recommendation,
                    "ranked_by": ranked_by,
                    "ranked_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "status": "active",
                }
                rankings.append(ranking_data)

                # Save to CSV
                write_csv("datasets/rankings.csv", ranking_data)

        # Sort by match percentage descending
        rankings.sort(key=lambda x: x["match_percentage"], reverse=True)

        print(f"✅ Created {len(rankings)} new rankings for job #{job_id}")
        return rankings

    def get_all_rankings(self):
        """Get all ranking records"""
        return read_csv("datasets/rankings.csv")

    def get_top_candidates(self, top_n=10):
        """Get top N candidates across all jobs"""
        rankings_df = read_csv("datasets/rankings.csv")
        if rankings_df.empty:
            return []

        top_candidates = rankings_df.nlargest(top_n, "match_percentage")
        return top_candidates.to_dict("records")
