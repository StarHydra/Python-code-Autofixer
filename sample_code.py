def find_duplicates(numbers):
    # Optimization: O(N^2) list membership checks with nested loop
    duplicates = []
    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            if numbers[i] == numbers[j] and numbers[i] not in duplicates:
                duplicates.append(numbers[i])
    return duplicates

def get_user_data(user_id):
    # Bug: referencing undefined variable database
    data = database.get(user_id)
    return data
