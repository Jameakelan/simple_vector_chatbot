from app.chatbot.tool import ResponseStatement, Tool
from app.chatbot.utils.helper.number_helper import NumberHelper
from app.chatbot.utils.singleton.food_recommendation import FoodRecommendation


class FoodRecommendingTool(Tool):

    def __init__(self) -> None:
        super().__init__(description="This tool for food recommending")
        self.numberHelper = NumberHelper()
        self.detected_sodium = None
        self.food_criteria_met = False

    def action(self, *args, **kwargs) -> ResponseStatement:
        response = ResponseStatement()
        try:
            if not self.food_criteria_met:
                response.text = 'กรุณาระบุข้อมูลเกี่ยวกับอาหารและค่าโซเดียมที่ต้องการคำแนะนำ'
                return response
                
            sodiums = self.numberHelper.get_digits(self.text)
            
            # Check if we found any sodium values
            if not sodiums or len(sodiums) == 0:
                # response.text = 'ไม่พบค่าโซเดียมในข้อความ กรุณาระบุค่าโซเดียมที่ต้องการ เช่น "อาหารโซเดียมต่ำกว่า 2000 mg"'
                response.confidence = 0.0
                return response
            
            # Validate sodium value is reasonable (0-10000 mg range)
            sodium_value = int(sodiums[0])
            if sodium_value < 0 or sodium_value > 10000:
                response.text = f'ค่าโซเดียม {sodium_value} mg ไม่อยู่ในช่วงที่เหมาะสม กรุณาระบุค่าระหว่าง 0-10000 mg'
                return response
            
            self.detected_sodium = sodium_value
            
            # Get food recommendation
            recommendation_result = FoodRecommendation(
                sodium=sodium_value,
                input_txt=self.text
            ).run()
            
            response.text = recommendation_result
            response.confidence = 1.0
            
        except ValueError as ve:
            print(f"ValueError in food recommendation: {ve}")
            response.text = 'ค่าโซเดียมที่ระบุไม่ถูกต้อง กรุณาระบุเป็นตัวเลข เช่น "อาหารโซเดียมต่ำกว่า 2000"'
        except Exception as e:
            print(f"Error in food recommendation: {e}")
            response.text = 'เกิดข้อผิดพลาดในการแนะนำอาหาร กรุณาลองใหม่อีกครั้ง หรือระบุข้อมูลให้ชัดเจนยิ่งขึ้น'
            
        return response

    def classify(self, text: str) -> float:
        self.text = text
        criteria_result = self.criteria()
        
        if criteria_result == 'food_rec':
            self.food_criteria_met = True
            return 1.0
        
        self.food_criteria_met = False
        return 0.0

    def criteria(self):
        """
        Check if the text contains food recommendation criteria
        
        Returns:
            str: 'food_rec' if criteria are met, None otherwise
        """
        try:
            # Enhanced keyword lists for better matching
            food_keywords = [
                'อาหาร', 'food', 'กิน', 'ทาน', 'eat', 'เมนู', 'menu',
                'สูตร', 'recipe', 'ประกอบอาหาร', 'cooking'
            ]
            
            sodium_keywords = [
                'โซเดียม', 'sodium', 'เกลือ', 'salt', 'na', 'โซดิ่ง',
                'ความเค็ม', 'salty', 'เค็ม'
            ]
            
            action_keywords = [
                'ควรกิน', 'ไม่ควรกิน', 'ไม่เกิน', 'ต่ำกว่า', 'สูงกว่า', 
                'มากกว่า', 'น้อยกว่า', 'แนะนำ', 'recommend', 'should eat',
                'avoid', 'limit', 'reduce', 'less than', 'more than',
                'under', 'below', 'above', 'maximum', 'minimum'
            ]
            
            # Convert to lowercase for case-insensitive matching
            text_lower = self.text.lower()
            
            # Check if text contains food-related keywords
            has_food_keyword = any(keyword.lower() in text_lower or keyword in self.text 
                                 for keyword in food_keywords)
            
            # Check if text contains sodium-related keywords  
            has_sodium_keyword = any(keyword.lower() in text_lower or keyword in self.text
                                   for keyword in sodium_keywords)
            
            # Check if text contains action keywords OR has numeric values
            has_action_or_number = (
                any(keyword.lower() in text_lower or keyword in self.text 
                    for keyword in action_keywords) or
                self.numberHelper.isContainDigit(self.text)
            )
            
            # All three conditions must be met
            if has_food_keyword and has_sodium_keyword and has_action_or_number:
                return 'food_rec'
                
            return None
            
        except Exception as e:
            print(f"Error in criteria evaluation: {e}")
            return None
