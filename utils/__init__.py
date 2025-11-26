import yaml
import os


def get_all_files(dir_path):
    file_paths = []
    for root, dirs, files in os.walk(dir_path):
        for file in files:
            file_path = os.path.join(root, file)
            file_paths.append(file_path)

    return file_paths


def get_yml_data(filepaths):
    """
    Load YAML data from a list of file paths.

    Args:
        filepaths (list): A list of file paths pointing to YAML files.

    Returns:
        list: A list containing the parsed YAML data from each file.
    """
    data_list = []
    for filepath in filepaths:
        try:
            with open(filepath, 'r', encoding='utf-8') as file:
                # Parse the YAML file content safely
                data = yaml.safe_load(file)
                data_list.append(data)
        except yaml.YAMLError as e:
            # Print an error message if YAML parsing fails for the file
            print(f"Error parsing YAML file {filepath}: {e}")
    return data_list


def yml_to_learn_format(data_list):
    """
    Convert parsed YAML data into a learning format.

    Each YAML data is expected to have:
      - 'categories': A list of strings used as context.
      - 'conversations': A list of lists, where the first element is the question
                         and the subsequent elements are answers.

    This function constructs a new dictionary for each conversation with:
      - 'context': A comma-separated string created from the categories.
      - 'question': The first element of the conversation list.
      - 'answer': A comma-separated string of the remaining elements in the conversation.

    Args:
        data_list (list): A list of parsed YAML data dictionaries.

    Returns:
        list: A list of dictionaries in the learning format.
    """
    learn_format = []
    for data in data_list:
        # Create a comma-separated context from categories (default to empty list if not found)
        context = ",".join(data.get('categories', []))
        # Process each conversation entry in the YAML data
        for conversation in data.get('conversations', []):
            if conversation:  # Ensure the conversation list is not empty
                question = conversation[0]
                # Join all answers with commas (if any exist)
                answer = ",".join(conversation[1:]) if len(
                    conversation) > 1 else ""
                learn_format.append({
                    'context': context,
                    'question': question,
                    'answer': answer
                })
    return learn_format
