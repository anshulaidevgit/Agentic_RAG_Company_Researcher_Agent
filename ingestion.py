import os
import json
from dotenv import load_dotenv

# --------------------------------------------------
# ENV SETUP
# --------------------------------------------------
load_dotenv()

# --------------------------------------------------
# LOAD DATA
# --------------------------------------------------
def load_glassdoor_data(file_path: str):
    with open(file_path, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data

# --------------------------------------------------
# PREPARE VECTORS
# --------------------------------------------------
def prepare_vectors_from_data(entry: dict) -> list[tuple[str, list[float], dict]]:
    vectors_to_upsert = []
    company_name = entry.get("company", "N/A")
    role_name = entry.get("role", "N/A")
    location_name = entry.get("location", "N/A")
    timestamp = entry.get("timestamp", "N/A")

    # Chunk 1: Basic company and role information
    base_text = f"Company: {company_name}. Role: {role_name}. Location: {location_name}."
    base_metadata = {
        "company": company_name,
        "role": role_name,
        "location": location_name,
        "timestamp": timestamp,
        "chunk_type": "base_info",
        "text": base_text
    }
    vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_base", [], base_metadata))

    # Chunk 2: Company research - general overview (if available)
    company_research = entry.get("company_research", {})
    base_info = company_research.get("raw_data", {}).get("base_info", {})
    if base_info:
        overview_text = f"Company Overview for {company_name}: Name - {base_info.get("name")}, Short Name - {base_info.get("shortName")}."
        # Add more details from base_info as needed
        overview_metadata = {
            "company": company_name,
            "role": role_name,
            "location": location_name,
            "timestamp": timestamp,
            "chunk_type": "company_overview",
            "text": overview_text
        }
        vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_overview", [], overview_metadata))

    # Chunk 3: Demographic Ratings (detailed for each category)
    demographic_ratings_data = company_research.get("raw_data", {}).get("reviews", {}).get("demographicRatingsRG", [])
    for category_idx, category_rating_entry in enumerate(demographic_ratings_data):
        category = category_rating_entry.get("category", "N/A")
        category_ratings_list = category_rating_entry.get("categoryRatings", [])

        for rating_detail_idx, rating_detail in enumerate(category_ratings_list):
            category_value = rating_detail.get("categoryValue", "N/A")
            ratings_obj = rating_detail.get("ratings", {})

            demographic_text = f"Demographic ratings for {company_name} - {category} ({category_value}): "
            for key, value in ratings_obj.items():
                demographic_text += f"{key.replace('rating', '').replace('Overall', 'Overall ').replace('And', ' And ').replace('Review', ' Review ').replace('Count', ' Count ').strip().capitalize()}: {value}. "
            
            demographic_metadata = {
                "company": company_name,
                "role": role_name,
                "location": location_name,
                "timestamp": timestamp,
                "chunk_type": "demographic_ratings",
                "category": category,
                "category_value": category_value,
                "text": demographic_text,
                "raw_ratings_data": ratings_obj
            }
            vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_demographic_{category}_{category_value}_{category_idx}_{rating_detail_idx}", [], demographic_metadata))

    # Chunk 3.5: Overall Employer Ratings
    overall_employer_ratings_data = company_research.get("raw_data", {}).get("reviews", {}).get("employerReviewsRG", {}).get("ratings", {})
    if overall_employer_ratings_data:
        overall_ratings_text = f"Overall employer ratings for {company_name}: "
        for key, value in overall_employer_ratings_data.items():
            if key != "ratedCeo": # Exclude nested object for now
                overall_ratings_text += f"{key.replace('rating', '').replace('Overall', 'Overall ').replace('And', ' And ').replace('Review', ' Review ').replace('Count', ' Count ').strip().capitalize()}: {value}. "

        overall_ratings_metadata = {
            "company": company_name,
            "role": role_name,
            "location": location_name,
            "timestamp": timestamp,
            "chunk_type": "overall_employer_ratings",
            "text": overall_ratings_text,
            "raw_ratings_data": overall_employer_ratings_data
        }
        vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_overall_employer_ratings", [], overall_ratings_metadata))


    # Chunk 4: Salary information (lines 83245-83265)
    salary_data = entry.get("company_research", {}).get("raw_data", {}).get("salary_data", {}).get("data", {})
    if salary_data:
        salary_text = f"Salary information for {company_name} {role_name} in {location_name}: "
        salary_text += f"Min Salary: {salary_data.get("min_salary", "N/A")} {salary_data.get("salary_currency", "N/A")}, "
        salary_text += f"Max Salary: {salary_data.get("max_salary", "N/A")} {salary_data.get("salary_currency", "N/A")}, "
        salary_text += f"Median Salary: {salary_data.get("median_salary", "N/A")} {salary_data.get("salary_currency", "N/A")}. "
        salary_text += f"Salaries updated at: {salary_data.get("salaries_updated_at", "N/A")}. "

        salary_metadata = {
            "company": company_name,
            "role": role_name,
            "location": location_name,
            "timestamp": timestamp,
            "chunk_type": "salary_info",
            "text": salary_text,
            "raw_salary_data": salary_data  # Store raw salary data as well
        }
        vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_salary", [], salary_metadata))

    # Chunk 5: Interview Reviews (lines 41533-41601)
    interview_reviews = company_research.get("raw_data", {}).get("interviews", {}).get("interviewReviewsRG", [])
    for idx, review in enumerate(interview_reviews):
        process_description = review.get("processDescription", "N/A")
        difficulty = review.get("difficulty", "N/A")
        experience = review.get("experience", "N/A")
        interview_outcome = review.get("outcome", "N/A")
        job_title = review.get("jobTitle", {}).get("text", "N/A")

        interview_text = f"Interview experience for {job_title} at {company_name}: "
        interview_text += f"Difficulty - {difficulty}, Experience - {experience}, Outcome - {interview_outcome}. "
        interview_text += f"Process Description: {process_description}."

        interview_metadata = {
            "company": company_name,
            "role": role_name,
            "location": location_name,
            "timestamp": timestamp,
            "chunk_type": "interview_review",
            "interview_id": review.get("id", f"idx_{idx}"),
            "job_title_interview": job_title,
            "difficulty": difficulty,
            "experience": experience,
            "outcome": interview_outcome,
            "text": interview_text
        }
        vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_interview_{idx}", [], interview_metadata))

    # Chunk 6: Employee Reviews (lines 1002-1161)
    employee_reviews = company_research.get("raw_data", {}).get("reviews", {}).get("employerReviewRG", [])
    for idx, review in enumerate(employee_reviews):
        summary = review.get("summary", "N/A")
        pros = review.get("pros", "N/A")
        cons = review.get("cons", "N/A")
        overall_rating = review.get("ratingOverall", "N/A")
        job_title_emp = review.get("jobTitle", {}).get("text", "N/A")

        employee_text = f"Employee review for {job_title_emp} at {company_name}: "
        employee_text += f"Overall Rating - {overall_rating}. "
        employee_text += f"Pros: {pros}. Cons: {cons}. Summary: {summary}."

        employee_metadata = {
            "company": company_name,
            "role": role_name,
            "location": location_name,
            "timestamp": timestamp,
            "chunk_type": "employee_review",
            "review_id": review.get("reviewId", f"idx_{idx}"),
            "job_title_employee": job_title_emp,
            "overall_rating": overall_rating,
            "ratingBusinessOutlook": review.get("ratingBusinessOutlook", "N/A"),
            "ratingCareerOpportunities": review.get("ratingCareerOpportunities", "N/A"),
            "ratingCeo": review.get("ratingCeo", "N/A"),
            "ratingCompensationAndBenefits": review.get("ratingCompensationAndBenefits", "N/A"),
            "ratingCultureAndValues": review.get("ratingCultureAndValues", "N/A"),
            "ratingDiversityAndInclusion": review.get("ratingDiversityAndInclusion", "N/A"),
            "ratingRecommendToFriend": review.get("ratingRecommendToFriend", "N/A"),
            "ratingSeniorLeadership": review.get("ratingSeniorLeadership", "N/A"),
            "ratingWorkLifeBalance": review.get("ratingWorkLifeBalance", "N/A"),
            "text": employee_text
        }
        vectors_to_upsert.append((f"{company_name}_{role_name}_{location_name}_employee_{idx}", [], employee_metadata))
    return vectors_to_upsert



if __name__ == "__main__":
    data_file = "data/glassdoor_amazon_sde_hyderabad.json"
    glassdoor_data = load_glassdoor_data(data_file)
    print(f"Loaded data from {data_file}")

    # Extract company, role, and location for dynamic filenames
    company_name = glassdoor_data.get("company", "unknown").replace(" ", "_")
    role_name = glassdoor_data.get("role", "unknown").replace(" ", "_")
    location_name = glassdoor_data.get("location", "unknown").replace(" ", "_")

    all_chunks = prepare_vectors_from_data(glassdoor_data)

    salary_chunks = []
    other_chunks = []

    for vec_id, _, metadata in all_chunks:
        if metadata["chunk_type"] == "salary_info" or \
           metadata["chunk_type"] == "demographic_ratings" or \
           metadata["chunk_type"] == "overall_employer_ratings":
            salary_chunks.append((vec_id, [], metadata))
        else:
            other_chunks.append((vec_id, [], metadata))

    # Write salary chunks to company_info.json
    company_info_output_file = f"{company_name}_info.json"
    with open(company_info_output_file, "w", encoding="utf-8") as outfile:
        json.dump(salary_chunks, outfile, indent=2)
    print(f"Successfully wrote {len(salary_chunks)} salary chunks to {company_info_output_file}")

    # Write other chunks to processed_glassdoor_amazon_sde_hyderabad.json
    processed_output_file = f"{company_name}_{role_name}_{location_name}_rag.json"
    with open(processed_output_file, "w", encoding="utf-8") as outfile:
        json.dump(other_chunks, outfile, indent=2)
    print(f"Successfully wrote {len(other_chunks)} other chunks to {processed_output_file}")


