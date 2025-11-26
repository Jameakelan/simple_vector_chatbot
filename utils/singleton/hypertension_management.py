class HypertensionManagement:

    def __init__(self, **kwargs):
        self.process_type = kwargs.get('process_type')
        self.systolic = kwargs.get('systolic')
        self.diastolic = kwargs.get('diastolic')

    def run(self):
        if self.process_type == 'explain':
            return self.explain()
        return None

    def explain(self):
        value = (f"ค่าความดันของเลือดสูงสุดขณะหัวใจห้องล่างบีบตัว {self.systolic} "
                 f"และ ความดันเลือดที่ต่ำสุดขณะหัวใจห้องล่างคลายตัว {self.diastolic}")

        recommendations = self.get_recommendations()

        if recommendations:
            return f"{value}\n\n{recommendations}"

        return f"{value}\n\nท่านควรรีบมาโรงพยาบาลเพื่อพบแพทย์โดยเร่งด่วน ถึงแม้จะไม่มีอาการผิดปกติใด ๆ"

    def get_recommendations(self):
        advice = (
            "ข้อควรปฏิบัติคือ\n"
            "1. ควรตรวจวัดความดันโลหิตอย่างสม่ำเสมอ (เช้า-เย็น) และจดบันทึกค่าความดันโลหิต\n"
            "2. ปรับพฤติกรรมการจัดการตนเองต่อเนื่อง (ลดโซเดียมในอาหาร เพิ่มการออกกำลังกายแบบแอโรบิก "
            "ลดความเครียดด้วยเทคนิคที่ถูกต้อง หลีกเลี่ยงแอลกอฮอล์ บุหรี่ และเครื่องดื่มที่มีคาเฟอีนในปริมาณสูง)\n"
            "3. รับประทานยาลดความดันโลหิตสูงตามคำแนะนำของแพทย์อย่างสม่ำเสมอ\n"
        )

        if 140 <= self.systolic <= 159 and 90 <= self.diastolic <= 99:
            return advice
        if 160 <= self.systolic <= 179 and 100 <= self.diastolic <= 109:
            return advice
        return None
