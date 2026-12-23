
from modules.ai_engine import extract_student_information

message = """
My name is Rahul.
I study B.Tech second year at NIT Raipur.
My college is in Chhattisgarh.
"""

result = extract_student_information(message)

print("\nExtracted Student Information:")

for key, value in result.items():

    print(f"{key}: {value}")

