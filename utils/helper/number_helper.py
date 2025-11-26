import re


class NumberHelper:
    """
    A class to help with number-related tasks
    """

    def __init__(self):
        pass

    @staticmethod
    def get_digits(text):
        """
        Get all digits from a given text

        Parameters
        ----------
        text : str
            The text to extract digits from

        Returns
        -------
        list
            A list of digits found in the text
        """
        if text is None:
            return []
        return re.findall(r'\d+', text)

    @staticmethod
    def get_digit(text) -> str:
        """
        Get the first digit from a given text

        Parameters
        ----------
        text : str
            The text to extract the first digit from

        Returns
        -------
        str
            The first digit found in the text, or empty string if no digits are found
        """
        digits = NumberHelper.get_digits(text)
        return digits[0] if digits else ""

    @staticmethod
    def isContainDigit(text) -> bool:
        """
        Check if the text contains any digits

        Parameters
        ----------
        text : str
            The text to check for digits

        Returns
        -------
        bool
            True if the text contains digits, False otherwise
        """
        if text is None:
            return False
        return any(char.isdigit() for char in text)


class BPNumberHelper(NumberHelper):
    """
    A subclass of NumberHelper that specializes in blood pressure-related tasks
    """

    def __init__(self):
        super().__init__()

    def search_bp(self, text):
        """
        Search for a blood pressure pattern in a given text

        Parameters
        ----------
        text : str
            The text to search for blood pressure patterns

        Returns
        -------
        str or None
            The matched blood pressure string if found, otherwise None
        """
        if text is None:
            return None
        
        bp = re.search(r'(\d+)[\s,\/]+(\d+)', text)
        if bp:
            return bp.group()
        return None

    def get_bp(self, text):
        """
        Get the blood pressure from a given text

        Parameters
        ----------
        text : str
            The text to extract blood pressure from

        Returns
        -------
        list
            A list of two numbers representing the blood pressure, if found. Otherwise, an empty list
        """
        if text is None:
            return []
        
        # Search for blood pressure pattern directly in text
        bp_match = re.search(r'(\d+)[\s,\/]+(\d+)', text)
        if bp_match:
            return [int(bp_match.group(1)), int(bp_match.group(2))]
        
        # If no pattern found, try to get individual digits
        digits = self.get_digits(text)
        if len(digits) >= 2:
            return [int(digits[0]), int(digits[1])]
        
        return []
