from app.chatbot.utils.helper.data_load_helper import DataLoadHelper
from app.chatbot.utils.helper.number_helper import NumberHelper
import os


class FoodRecommendation():

    """
    A class to handle food recommendation based on sodium input.

    This class will use the given sodium input to filter a food dataset.
    The filtered dataset will be stored as an attribute of this class.

    Parameters
    ----------
    kwargs : dict
        A dictionary containing the following parameters:
        - sodium : int
            The target sodium intake
        - group : str
            The group of food to filter by
        - input_txt : str
            The text to search for blood pressure keywords
        - food_data_path : str
            The path to the food dataset file

    Attributes
    ----------
    sodium : int
        The target sodium intake
    group : str
        The group of food to filter by
    input_txt : str
        The text to search for blood pressure keywords
    food_data_path : str
        The path to the food dataset file
    operand : str
        The operand to use for filtering the dataset
    numberhelper : NumberHelper
        An instance of the NumberHelper class
    food_data : pandas.DataFrame
        The filtered food dataset
    """

    def __init__(self, **kwargs):
        """
        Initialize FoodRecommendation with validation and error handling
        """
        self.sodium = kwargs.get('sodium')
        self.group = kwargs.get('group')
        self.input_txt = kwargs.get('input_txt', '')
        self.food_data_path = kwargs.get('food_data_path')
        self.operand = 'less_than'
        self.numberhelper = NumberHelper()
        
        # Set default food data path if not provided
        if not self.food_data_path:
            self.food_data_path = 'app/data/food_dataset.xlsx'
        
        # Validate and load food data with error handling
        try:
            if not os.path.exists(self.food_data_path):
                raise FileNotFoundError(f"Food dataset not found at {self.food_data_path}")
            
            self.food_data = DataLoadHelper.load_excel(self.food_data_path)
            
            # Validate required columns exist
            required_columns = ['name', 'sodium_gram']
            missing_columns = [col for col in required_columns if col not in self.food_data.columns]
            if missing_columns:
                raise ValueError(f"Missing required columns in food dataset: {missing_columns}")
                
        except Exception as e:
            print(f"Error loading food data: {e}")
            self.food_data = None

    def run(self):
        """
        Main execution method with enhanced error handling
        """
        if self.food_data is None:
            return "ขออภัย ไม่สามารถโหลดข้อมูลอาหารได้ กรุณาลองใหม่อีกครั้ง"
        
        if not self.sodium or self.sodium <= 0:
            return "กรุณาระบุค่าโซเดียมที่ถูกต้อง (มากกว่า 0)"
        
        # Use empty string as default if input_txt is None
        input_text = self.input_txt or ""
        self.operand = self.compute_operand(input_text)
        
        if self.group is not None:
            return self.rec_based_group()
        else:
            return self.rec_all_menu(self.operand)

    def compute_operand(self, input_txt: str) -> str:
        """
        Determine the comparison operand based on input text
        
        Args:
            input_txt: Input text to analyze
            
        Returns:
            str: 'less_than', 'more_than', or 'equal'
        """
        if not input_txt:
            return 'less_than'  # Default to less_than if no input
            
        # Extract the numeric values
        digits = self.numberhelper.get_digits(input_txt)
        contains_food = 'อาหาร' in input_txt or 'food' in input_txt.lower()
        contains_sodium = 'โซเดียม' in input_txt or 'sodium' in input_txt.lower()

        # Proceed only if all conditions are met to determine the operand
        if digits and len(digits) > 0 and contains_food and contains_sodium:
            # Check for comparison keywords
            lower_keywords = ['ต่ำกว่า', 'น้อยกว่า', 'less than', 'below', 'under']
            higher_keywords = ['มากกว่า', 'สูงกว่า', 'more than', 'above', 'over']
            limit_keywords = ['ไม่เกิน', 'ไม่เกิน', 'not exceed', 'maximum', 'limit']
            
            text_lower = input_txt.lower()
            
            if any(keyword in input_txt or keyword in text_lower for keyword in lower_keywords + limit_keywords):
                return 'less_than'
            elif any(keyword in input_txt or keyword in text_lower for keyword in higher_keywords):
                return 'more_than'
            else:
                return 'less_than'  # Default for health recommendations

        return 'less_than'  # Safe default

    def convert_operand(self):
        """
        Convert operand to Thai description
        """
        operand_map = {
            'less_than': 'น้อยกว่า',
            'more_than': 'มากกว่า',
            'equal': 'เท่ากับ'
        }
        return operand_map.get(self.operand, 'น้อยกว่า')

    def rec_based_group(self):
        """
        Placeholder for group-based recommendations
        """
        return "การแนะนำอาหารตามกลุ่ม ยังไม่ได้พัฒนาในขณะนี้"

    def rec_all_menu(self, operand='less_than', top_n=10):
        """
        Recommend foods based on sodium content with improved error handling
        
        Args:
            operand: Comparison operator ('less_than', 'more_than', 'equal')
            top_n: Number of recommendations to return
            
        Returns:
            str: Formatted recommendation text
        """
        # Check if data is available
        if self.food_data is None:
            return "ขออภัย ไม่สามารถโหลดข้อมูลอาหารได้"
        
        try:
            # Filter data based on operand
            if operand == 'less_than':
                food_rec = self.food_data[self.food_data['sodium_gram'] < self.sodium]
            elif operand == 'more_than':
                food_rec = self.food_data[self.food_data['sodium_gram'] > self.sodium]
            elif operand == 'equal':
                food_rec = self.food_data[self.food_data['sodium_gram'] == self.sodium]
            else:
                food_rec = self.food_data[self.food_data['sodium_gram'] < self.sodium]
            
            # Check if any recommendations found
            if food_rec.empty:
                return f"ไม่มีอาหารที่มีโซเดียม{self.convert_operand()} {self.sodium} mg"
            
            # Build recommendation list efficiently
            food_items = []
            
            # Get top_n recommendations
            top_foods = food_rec.head(top_n)
            
            for idx, (_, food) in enumerate(top_foods.iterrows(), 1):
                food_name = food.get('name', 'ไม่ระบุชื่อ')
                food_sodium = food.get('sodium_gram', 0)
                food_items.append(f"{idx}. {food_name} ({food_sodium} mg)")
            
            # Format final response
            if food_items:
                items_text = "\n".join(food_items)
                header = f"**รายการอาหารที่มีโซเดียม{self.convert_operand()} {self.sodium} mg มีดังนี้:**\n\n"
                return f"{header}{items_text}"
            else:
                return f"ไม่มีอาหารที่มีโซเดียม{self.convert_operand()} {self.sodium} mg"
                
        except KeyError as ke:
            return f"ข้อผิดพลาด: ไม่พบคอลัมน์ {ke} ในข้อมูลอาหาร"
        except Exception as e:
            print(f"Error in rec_all_menu: {e}")
            return "เกิดข้อผิดพลาดในการค้นหาอาหาร กรุณาลองใหม่อีกครั้ง"

    def set_operand_sodium(self, operand='less_than', sodium=100):
        """
        Set operand and sodium values with validation
        
        Args:
            operand: Comparison operator
            sodium: Sodium amount in mg
        """
        # Validate operand
        valid_operands = ['less_than', 'more_than', 'equal']
        self.operand = operand if operand in valid_operands else 'less_than'
        
        # Validate sodium (ensure it's positive number)
        try:
            self.sodium = max(0, float(sodium))
        except (ValueError, TypeError):
            self.sodium = 100  # Default value
            
    def set_sodium(self, sodium):
        """
        Set sodium value with validation
        
        Args:
            sodium: Sodium amount in mg
        """
        try:
            self.sodium = max(0, float(sodium))
        except (ValueError, TypeError):
            self.sodium = 100  # Default fallback
