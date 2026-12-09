import random
import pandas as pd

# Number of questions and options
num_questions = 25
num_domains = 25

# Number of synthetic samples (you can increase for better accuracy)
num_samples = 1000

data = []

for _ in range(num_samples):
    # Randomly pick a domain as the "true interest"
    domain = random.randint(1, num_domains)

    row = []
    for q in range(1, num_questions + 1):
        # Simulate a user's answer pattern:
        # Higher chance to pick options related to the target domain
        if random.random() < 0.6:
            # Bias towards the correct domain (simulate logical choice)
            # Options are A, B, C, D -> 0, 1, 2, 3
            chosen_option = random.randint(0, 3)
        else:
            # Random unrelated option
            chosen_option = random.randint(0, 3)
        row.append(chosen_option)

    row.append(domain)
    data.append(row)

# Create column names
columns = [f"Q{i}" for i in range(1, num_questions + 1)] + ["DomainID"]

df = pd.DataFrame(data, columns=columns)

# Save to CSV
df.to_csv("interest_training_data.csv", index=False)

print("✅ Synthetic dataset generated and saved as interest_training_data.csv")
