from app.chatbot.decorator import tool
from app.chatbot.tool import ResponseStatement, Tool
from app.chatbot.utils.helper.number_helper import NumberHelper


class HealthDataAssessmentTool(Tool):

    def __init__(self) -> None:
        super().__init__(description="This tool for comprehensive assessment of health data including stress, heart rate, oxygen levels, and sodium levels. Blood pressure assessment is handled by BPAlertSwitchingTool.")
        self.register_tools = [
            # HypertensionTool moved to BPAlertSwitchingTool for better admin integration
            # StreetTool(), 
            # HeartRateOxygenTool()
            SodiumTool()
        ]

    def action(self, *args, **kwargs) -> ResponseStatement:
        if hasattr(self, 'selected_tool'):
            return self.selected_tool.action(*args, **kwargs)
        else:
            return ResponseStatement(text="ขออภัย ไม่สามารถประมวลผลข้อมูลสุขภาพได้ กรุณาลองใหม่อีกครั้ง")

    def classify(self, text: str) -> float:
        """Classify text and select the most appropriate health assessment tool"""
        self.text = text
        best_score = 0
        best_tool = None
        
        for tool in self.register_tools:
            score = tool.classify(text)
            if score >= tool.selected_threshold and score > best_score:
                best_score = score
                best_tool = tool
        
        if best_tool:
            self.selected_tool = best_tool
            return best_score
            
        return 0


class SodiumTool(Tool):

    def __init__(self) -> None:
        super().__init__(description="This tool for assessment of sodium levels with Thai medical guidelines and dietary recommendations")

    def action(self, *args, **kwargs) -> ResponseStatement:
        digits = NumberHelper.get_digits(self.text)
        if len(digits) >= 1:
            sodium_value = int(digits[0])
            
            # Validate sodium level ranges
            # if not self._is_valid_sodium_range(sodium_value):
            #     return ResponseStatement(text=f"ค่าโซเดียม {sodium_value} mg/dL ดูเหมือนจะไม่ถูกต้อง กรุณาตรวจสอบและวัดใหม่")
            
            response = self._get_sodium_assessment(sodium_value)
            return ResponseStatement(text=response)
        
        return ResponseStatement(text="กรุณาระบุค่าโซเดียมให้ครบถ้วน เช่น 140 mg/dL หรือ 140 มิลลิโมล/ลิตร")

    def _is_valid_sodium_range(self, sodium: int) -> bool:
        """Validate if sodium value is in reasonable range"""
        # Normal range is typically 135-145 mEq/L or mg/dL
        # Extended range for pathological conditions: 100-200
        return 100 <= sodium <= 200

    def _get_sodium_assessment(self, sodium: int) -> str:
        """Provide detailed sodium assessment based on Thai medical guidelines"""
        
        # Severe Hypernatremia (>160 mg/dL)
        if sodium > 160:
            return f"""🚨 **ค่าโซเดียม {sodium} mg/dL - ระดับสูงมากอันตราย (Severe Hypernatremia)**

⚠️ **อาการที่อาจพบ:**
• กระหายน้ำมาก
• ปวดหัว วิงเวียน
• อ่อนเพลีย สับสน
• ตัวร้อน แห้ง
• ชักได้ในรายที่รุนแรง"""

        # Moderate Hypernatremia (150-160 mg/dL)
        elif 150 <= sodium <= 160:
            return f"""⚠️ **ค่าโซเดียม {sodium} mg/dL - ระดับสูงกว่าปกติ (Moderate Hypernatremia)**

**แนวทางการดูแล:**
1. **ดื่มน้ำให้เพียงพอ** - อย่างน้อย 2-3 ลิตรต่อวัน
2. **ลดการบริโภคโซเดียม:**
   • หลีกเลี่ยงเกลือ น้ำปลา ซีอิ๊ว น้ำจิ้ม
   • งดอาหารกระป๋อง อาหารแปรรูป
   • หลีกเลี่ยงขนมขบเคี้ยวรสเค็ม
   • ลดอาหารหมักดอง เช่น กิมจิ เต้าเจี้ยว"""

        # Mild Hypernatremia (146-149 mg/dL)
        elif 146 <= sodium <= 149:
            return f"""⚡ **ค่าโซเดียม {sodium} mg/dL - ระดับสูงเล็กน้อย (Mild Hypernatremia)**

**คำแนะนำการดูแล:**
1. **เพิ่มการดื่มน้ำ:**
   • ดื่มน้ำเปล่า 8-10 แก้วต่อวัน
   • หลีกเลี่ยงเครื่องดื่มที่มีคาเฟอีนสูง
   • ดื่มน้ำผลไม้สด (ไม่เติมเกลือ)

2. **ปรับการบริโภคอาหาร:**
   • ลดเกลือในการปรุงอาหาร
   • เลือกอาหารสด แทนอาหารแปรรูป
   • เพิ่มผัก ผลไม้ที่มีน้ำสูง เช่น แตงโม แตงกวา
"""

        # Normal Range (135-145 mg/dL)
        elif 135 <= sodium <= 145:
            return f"""✅ **ค่าโซเดียม {sodium} mg/dL - ระดับปกติ**

**ยอดเยี่ยม! ค่าโซเดียมของท่านอยู่ในเกณฑ์ปกติ**

**คำแนะนำในการดูแลรักษา:**
1. **คงการบริโภคโซเดียมในระดับปกติ:**
   • ไม่เกิน 1,500-2,300 mg ต่อวัน (ประมาณ 1 ช้อนชา)
   • ใช้เครื่องเทศและสมุนไพรแทนเกลือในการปรุงรส

2. **ดื่มน้ำให้เพียงพอ:**
   • 6-8 แก้วต่อวัน
   • เพิ่มเมื่อออกกำลังกายหรืออากาศร้อน

3. **รับประทานอาหารที่หลากหลาย:**
   • ผัก ผลไม้สด
   • โปรตีนไม่ติดมัน
   • ธัญพืชไม่ขัดสี

🎯 **คงระดับนี้ไว้เพื่อสุขภาพที่ดี!**"""

        # Mild Hyponatremia (130-134 mg/dL)
        elif 130 <= sodium <= 134:
            return f"""⬇️ **ค่าโซเดียม {sodium} mg/dL - ระดับต่ำเล็กน้อย (Mild Hyponatremia)**

**คำแนะนำการดูแล:**
1. **ปรับการดื่มน้ำ:**
   • ดื่มน้ำพอเหมาะ ไม่มากเกินไป
   • หลีกเลี่ยงการดื่มน้ำมากๆ ในเวลาสั้น
   • เลือกเครื่องดื่มที่มีอิเล็กโทรไลต์

2. **เพิ่มโซเดียมเล็กน้อย:**
   • เพิ่มเกลือในอาหารเล็กน้อย
   • ซุปใส น้ำซุปกระดูก
   • หลีกเลี่ยงยาขับปัสสาวะ (ถ้าไม่จำเป็น)"""

        # Moderate Hyponatremia (125-129 mg/dL)
        elif 125 <= sodium <= 129:
            return f"""⚠️ **ค่าโซเดียม {sodium} mg/dL - ระดับต่ำกว่าปกติ (Moderate Hyponatremia)**

**อาการที่อาจพบ:**
• ปวดหัว วิงเวียน
• คลื่นไส้ อาเจียน
• อ่อนเพลีย ง่วงซึม
• ตะคริวกล้ามเนื้อ
• สับสนได้ในรายที่รุนแรง"""

        # Severe Hyponatremia (<125 mg/dL)
        else:  # sodium < 125
            return f"""🚨 **ค่าโซเดียม {sodium} mg/dL - ระดับต่ำมาก (Severe Hyponatremia)**

⚠️ **อาการอันตรายที่อาจพบ:**
• สับสน วิตกกังวลรุนแรง
• ชัก สั่น
• หมดสติได้
• อ่อนเพลียมาก ไม่มีแรง
• คลื่นไส้ อาเจียนรุนแรง"""

    def classify(self, text: str) -> float:
        """Classify text for sodium level assessment"""
        try:
            self.text = text
            text_lower = text.lower()
            
            # Keywords for sodium detection
            self.criteria_rule = {
                "rules": [
                    "โซเดียม", "sodium", "na", "เกลือ", "เกลือในเลือด",
                    "เลือดเค็ม", "อิเล็กโทรไลต์", "electrolyte",
                    "น้ำเกลือ", "ไฮโปนาเตรเมีย", "ไฮเปอร์นาเตรเมีย",
                    "hyponatremia", "hypernatremia", "mg/dl", "meq/l", "mmol/l"
                ]
            }
            
            # Check for sodium-related keywords
            if any(r in text_lower for r in self.criteria_rule["rules"]):
                digits = NumberHelper.get_digits(text)
                if len(digits) >= 1:
                    sodium_value = int(digits[0])
                    # Validate sodium range
                    if 100 <= sodium_value <= 200:
                        return 1.0
                    # Extended range for pathological cases
                    elif 80 <= sodium_value <= 250:
                        return 0.8
            
            return 0
        except Exception as e:
            print(f"Error in SodiumTool classification: {e}")
            return 0


class HypertensionTool(Tool):

    def __init__(self) -> None:
        super().__init__(description="This tool for assessment of hypertension with Thai medical guidelines")

    def action(self, *args, **kwargs) -> ResponseStatement:
        digits = NumberHelper.get_digits(self.text)
        if len(digits) >= 2:
            systolic = int(digits[0])
            diastolic = int(digits[1])
            
            # Validate blood pressure ranges
            if not self._is_valid_bp_range(systolic, diastolic):
                return ResponseStatement(text=f"ค่าความดัน {systolic}/{diastolic} ดูเหมือนจะไม่ถูกต้อง กรุณาตรวจสอบและวัดใหม่")
            
            response = self._get_bp_assessment(systolic, diastolic)
            return ResponseStatement(text=response)
        
        return ResponseStatement(text="กรุณาระบุค่าความดันให้ครบถ้วน เช่น 120/80 มิลลิเมตรปรอท")

    def _is_valid_bp_range(self, systolic: int, diastolic: int) -> bool:
        """Validate if blood pressure values are in reasonable range"""
        return (50 <= systolic <= 250 and 30 <= diastolic <= 150 and systolic > diastolic)

    def _get_bp_assessment(self, systolic: int, diastolic: int) -> str:
        """Provide detailed blood pressure assessment based on Thai medical guidelines"""
        bp_reading = f"{systolic}/{diastolic}"
        
        # Critical/Emergency Level (≥180/110)
        if systolic >= 180 or diastolic >= 110:
            return f"""🚨 **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ระดับอันตราย**

**ท่านควรรีบมาโรงพยาบาลเพื่อพบแพทย์โดยเร่งด่วน ถึงแม้จะไม่มีอาการผิดปกติใดๆ**

⚠️ ความดันโลหิตในระดับนี้อาจทำให้เกิดภาวะแทรกซ้อนร้ายแรงได้ เช่น:
• โรคหัวใจ
• โรคหลอดเลือดสมอง
• ไตวาย

📞 หากมีอาการ เช่น ปวดหัวรุนแรง เจ็บหน้าอก หายใจลำบาก ชาแขนขา พูดไม่ชัด ให้รีบไปห้องฉุกเฉินทันที"""

        # Stage 2 Hypertension (160-179/100-109)
        elif (160 <= systolic <= 179) or (100 <= diastolic <= 109):
            return f"""⚠️ **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ความดันโลหิตสูงระยะที่ 2**

**แนวทางการดูแล:**
1. **ตรวจวัดความดันโลหิตอย่างสม่ำเสมอ** (เช้า-เย็น) และจดบันทึกค่าความดันโลหิต
2. **ปรับพฤติกรรมการจัดการตนเองอย่างต่อเนื่อง:**
   • ลดโซเดียมในอาหาร (เกลือ น้ำปลา ซอสต่างๆ)
   • เพิ่มการออกกำลังกายแบบแอโรบิก อย่างน้อย 30 นาที วันละ 5 ครั้งต่อสัปดาห์
   • ลดความเครียดด้วยเทคนิคที่ถูกต้อง (สมาधิ โยคะ การหายใจลึก)
   • หลีกเลี่ยงแอลกอฮอล์ บุหรี่ และเครื่องดื่มที่มีคาเฟอีนในปริมาณสูง
3. **รับประทานยาลดความดันโลหิตสูงตามคำแนะนำของแพทย์อย่างสม่ำเสมอ**

🏥 **ควรพบแพทย์เพื่อปรับยาและติดตามอย่างใกล้ชิด**"""

        # Stage 1 Hypertension (140-159/90-99)
        elif (140 <= systolic <= 159) or (90 <= diastolic <= 99):
            return f"""⚠️ **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ความดันโลหิตสูงระยะที่ 1**

**แนวทางการดูแล:**
1. **ตรวจวัดความดันโลหิตอย่างสม่ำเสมอ** (เช้า-เย็น) และจดบันทึกค่าความดันโลหิต
2. **ปรับพฤติกรรมการจัดการตนเองอย่างต่อเนื่อง:**
   • ลดโซเดียมในอาหาร (เกลือ น้ำปลา ซอสต่างๆ)
   • เพิ่มการออกกำลังกายแบบแอโรบิก อย่างน้อย 30 นาที วันละ 5 ครั้งต่อสัปดาห์
   • ลดความเครียดด้วยเทคนิคที่ถูกต้อง (สมาธิ โยคะ การหายใจลึก)
   • หลีกเลี่ยงแอลกอฮอล์ บุหรี่ และเครื่องดื่มที่มีคาเฟอีนในปริมาณสูง
   • ควบคุมน้ำหนักให้อยู่ในเกณฑ์ปกติ
3. **รับประทานยาลดความดันโลหิตสูงตามคำแนะนำของแพทย์อย่างสม่ำเสมอ**

📋 **ควรติดตามผลกับแพทย์อย่างสม่ำเสมอ ทุก 1-3 เดือน**"""

        # High Normal (130-139/85-89)
        elif (130 <= systolic <= 139) or (85 <= diastolic <= 89):
            return f"""⚡ **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ความดันโลหิตสูงกว่าปกติ**

**คำแนะนำ:**
• ควรเริ่มปรับเปลี่ยนพฤติกรรมการดูแลสุขภาพ
• ลดการบริโภคอาหารเค็ม และเพิ่มการออกกำลังกาย
• ตรวจวัดความดันโลหิตสม่ำเสมอ เพื่อเฝ้าระวังแนวโน้ม
• หากมีปัจจัยเสี่ยงอื่น (เบาหวาน โรคไต ประวัติครอบครัว) ควรพบแพทย์เพื่อประเมินเพิ่มเติม

💡 **การปรับพฤติกรรมตั้งแต่ตอนนี้จะช่วยป้องกันความดันโลหิตสูงในอนาคต**"""

        # Normal (120-129/<85)
        elif 120 <= systolic <= 129 and diastolic < 85:
            return f"""✅ **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ระดับปกติ**

**คำแนะนำในการดูแลรักษา:**
• รักษาพฤติกรรมการดูแลสุขภาพที่ดีต่อไป
• ออกกำลังกายสม่ำเสมอ
• รับประทานอาหารที่มีประโยชน์ ลดอาหารเค็ม
• ตรวจสุขภาพประจำปี

🎯 **ค่าความดันโลหิตของท่านอยู่ในเกณฑ์ดี ให้คงไว้ต่อไป!**"""

        # Optimal (<120/<80)
        elif systolic < 120 and diastolic < 80:
            return f"""🎉 **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ระดับเหมาะสมที่สุด**

**ยอดเยี่ยม! ค่าความดันโลหิตของท่านอยู่ในระดับที่ดีที่สุด**

**แนวทางการดูแลรักษาให้คงสภาพ:**
• รักษาพฤติกรรมการดูแลสุขภาพที่ดีต่อไป
• ออกกำลังกายสม่ำเสมอ
• รับประทานอาหารที่หลากหลาย มีประโยชน์
• หลีกเลี่ยงความเครียด
• งดสูบบุหรี่และดื่มแอลกอฮอล์

💪 **คงความดีนี้ไว้เพื่อสุขภาพหัวใจและหลอดเลือดที่แข็งแรงตลอดไป!**"""

        # Low blood pressure
        else:
            return f"""⬇️ **ค่าความดันโลหิต {bp_reading} มิลลิเมตรปรอท - ความดันโลหิตต่ำ**

**คำแนะนำ:**
• หากไม่มีอาการ (วิงเวียน เป็นลม อ่อนเพลีย) ไม่จำเป็นต้องกังวล
• ควรดื่มน้ำให้เพียงพอ
• หลีกเลี่ยงการลุกขึ้นยืนอย่างรวดเร็ว
• หากมีอาการผิดปกติ ควรพบแพทย์เพื่อหาสาเหตุ

💡 **ความดันโลหิตต่ำบางครั้งอาจเป็นธรรมชาติของร่างกาย แต่ควรเฝ้าติดตาม**"""

    def classify(self, text: str) -> float:
        """Enhanced classification for blood pressure related text"""
        try:
            self.text = text
            text_lower = text.lower()
            
            # Extended keywords for better detection
            self.criteria_rule = {
                "rules": [
                    "ความดัน", "ความดันโลหิต", "blood pressure", "bp", "mmhg", "มิลลิเมตรปรอท",
                    "ปรอท", "systolic", "diastolic", "ซิสโตลิค", "ไดแอสโตลิค",
                    "อัตราการเต้นของหัวใจ", "heart rate", "pulse", "ชีพจร"
                ]
            }
            
            # Check for blood pressure keywords
            if any(r in text_lower for r in self.criteria_rule["rules"]):
                digits = NumberHelper.get_digits(text)
                # Need at least 2 numbers for systolic/diastolic
                if len(digits) >= 2:
                    systolic = int(digits[0])
                    diastolic = int(digits[1])
                    # Basic validation - systolic should be higher than diastolic and in reasonable range
                    if 50 <= systolic <= 250 and 30 <= diastolic <= 150 and systolic > diastolic:
                        return 1.0
                    # Single digit might be heart rate or partial BP reading
                    elif len(digits) == 1 and 40 <= int(digits[0]) <= 200:
                        return 0.7  # Lower confidence for single number
            
            return 0
        except Exception as e:
            print(f"Error in HypertensionTool classification: {e}")
            return 0
