from flask import Flask, render_template, request, jsonify, session
from datetime import datetime
import json
import random
import re

app = Flask(__name__)
app.secret_key = 'your_secret_key_here'  # 在实际应用中请使用更安全的密钥

# 天干地支数据
TIAN_GAN = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"]
DI_ZHI = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"]

# 生肖数据
SHENG_XIAO = ["鼠", "牛", "虎", "兔", "龙", "蛇", "马", "羊", "猴", "鸡", "狗", "猪"]

# 农历月份数据（简化版）
LUNAR_MONTHS = ["正", "二", "三", "四", "五", "六", "七", "八", "九", "十", "冬", "腊"]

def calculate_bazi(year, month, day, hour=12):
    """
    计算生辰八字（简化版，实际应用需要完整算法）
    """
    # 简化算法：根据年份、月份、日期计算天干地支
    # 注意：这是简化版本，实际八字计算需要复杂的农历转换和时辰计算
    
    # 年柱计算（简化）
    gan_index = (year - 4) % 10
    zhi_index = (year - 4) % 12
    year_pillar = TIAN_GAN[gan_index] + DI_ZHI[zhi_index]
    
    # 月柱计算（简化）
    month_gan_index = ((year % 10) * 2 + month) % 10
    month_zhi_index = (month + 1) % 12
    month_pillar = TIAN_GAN[month_gan_index] + DI_ZHI[month_zhi_index]
    
    # 日柱计算（简化）
    day_gan_index = (day * 5 + 15) % 10
    day_zhi_index = (day * 3 + 7) % 12
    day_pillar = TIAN_GAN[day_gan_index] + DI_ZHI[day_zhi_index]
    
    # 时柱计算（简化）
    hour_gan_index = ((day % 10) * 2 + hour // 2) % 10
    hour_zhi_index = (hour // 2) % 12
    hour_pillar = TIAN_GAN[hour_gan_index] + DI_ZHI[hour_zhi_index]
    
    # 生肖
    shengxiao = SHENG_XIAO[(year - 4) % 12]
    
    return {
        "year": year_pillar,
        "month": month_pillar,
        "day": day_pillar,
        "hour": hour_pillar,
        "shengxiao": shengxiao,
        "bazi": f"{year_pillar}{month_pillar}{day_pillar}{hour_pillar}"
    }

def generate_ai_prediction(bazi, prediction_type):
    """
    生成AI预测结果（模拟AI大模型输出）
    在实际应用中，这里可以调用真正的AI模型API
    """
    # 模拟AI生成的不同类型预测
    predictions = {
        "love": [
            "未来十年，你的感情运势呈上升趋势。前三年可能遇到一些波折，但第四年起将有稳定感情关系出现。",
            "关键机遇：2025年秋季可能遇到灵魂伴侣，2028年可能有婚姻之喜。",
            "需要注意：2026年避免因工作忽视感情，2029年需注意沟通问题。",
            "感情发展建议：多参与社交活动，培养共同兴趣爱好，保持真诚沟通。",
            "有利方位：东方和南方，可增加桃花运势。",
            "适合伴侣类型：与你生肖相合或五行互补的人。",
            "感情稳定期：2030-2033年，感情生活将更加和谐稳定。",
            "情感转折点：2027年可能经历重要情感决策，需慎重考虑。",
            "家庭关系：2031年左右可能迎来家庭新成员。",
            "长期展望：感情生活将随着年龄增长愈加美满。"
        ],
        "career": [
            "未来十年，你的事业将经历三个阶段：积累期（前3年）、突破期（中4年）和稳定期（后3年）。",
            "关键机遇：2025年有重要项目机会，2028年可能获得晋升，2031年考虑创业或转行。",
            "行业建议：适合从事与木、火属性相关的行业，如教育、文化、科技等。",
            "贵人方位：北方和西方，可能遇到事业上的贵人。",
            "能力提升：2026-2027年是学习新技能的好时机，建议投资自我提升。",
            "合作关系：2029年可能建立重要商业伙伴关系，需谨慎选择合作伙伴。",
            "财务转折：2030年左右可能有重大财务收益，需合理规划。",
            "职业变动：2027年和2032年可能出现工作变动机会。",
            "领导关系：注意2026年与上级的沟通，保持良好关系。",
            "长期发展：2033年后事业将进入新的稳定发展期。"
        ],
        "noble": [
            "未来十年，你将遇到多位贵人相助，分别在事业、感情和生活不同领域。",
            "关键机遇：2025年可能遇到职场贵人，2028年遇到情感贵人，2031年遇到人生导师。",
            "贵人特征：年龄比你大5-10岁，属相为猴、鼠或龙的人可能对你帮助最大。",
            "相遇场所：工作场合、学术交流或文化活动中最容易遇到贵人。",
            "识别方法：注意那些在你困难时主动提供帮助的人。",
            "维护关系：保持真诚，适时回报，建立长期互惠关系。",
            "贵人类型：2026年可能遇到财务方面的贵人，2029年遇到健康方面的支持者。",
            "避免事项：不要过度依赖贵人，保持自身独立发展能力。",
            "寻找方向：东方和东南方是贵人方位，可多加留意。",
            "长期关系：与贵人建立的关系可能持续影响你未来二十年的人生轨迹。"
        ]
    }
    
    # 根据八字和预测类型生成个性化内容
    type_names = {
        "love": "爱情",
        "career": "事业", 
        "noble": "贵人"
    }
    
    # 模拟AI生成的个性化预测
    base_prediction = predictions.get(prediction_type, predictions["career"])
    
    # 添加个性化内容（基于八字）
    personalized = [
        f"根据您的八字「{bazi}」分析，",
        f"您的命格与{type_names[prediction_type]}运势有以下特点："
    ]
    
    # 随机选择几条预测内容
    selected_predictions = random.sample(base_prediction, 5)
    
    return personalized + selected_predictions

@app.route('/')
def index():
    """页面1：输入生日"""
    return render_template('index.html')

@app.route('/calculate_bazi', methods=['POST'])
def calculate_bazi_api():
    """计算生辰八字API"""
    try:
        data = request.json
        year = int(data.get('year'))
        month = int(data.get('month'))
        day = int(data.get('day'))
        
        # 验证日期有效性
        if year < 1900 or year > 2100:
            return jsonify({"error": "请输入1900-2100之间的年份"}), 400
        
        if month < 1 or month > 12:
            return jsonify({"error": "月份必须在1-12之间"}), 400
        
        if day < 1 or day > 31:
            return jsonify({"error": "日期必须在1-31之间"}), 400
        
        # 计算生辰八字
        bazi_result = calculate_bazi(year, month, day)
        
        # 存储到session中
        session['bazi'] = bazi_result
        session['birth_date'] = f"{year}年{month}月{day}日"
        
        return jsonify({
            "success": True,
            "bazi": bazi_result
        })
    except Exception as e:
        return jsonify({"error": f"计算失败: {str(e)}"}), 500

@app.route('/select')
def select_page():
    """页面2：选择预测类型"""
    bazi_data = session.get('bazi', {})
    if not bazi_data:
        # 如果没有八字数据，重定向到首页
        return render_template('index.html')
    
    return render_template('select.html', bazi_data=bazi_data)

@app.route('/get_prediction', methods=['POST'])
def get_prediction():
    """获取AI预测结果"""
    try:
        data = request.json
        prediction_type = data.get('type')
        
        if prediction_type not in ['love', 'career', 'noble']:
            return jsonify({"error": "无效的预测类型"}), 400
        
        # 获取八字数据
        bazi_data = session.get('bazi', {})
        bazi_str = bazi_data.get('bazi', '未知八字')
        
        # 生成AI预测
        prediction = generate_ai_prediction(bazi_str, prediction_type)
        
        # 存储预测类型到session
        session['prediction_type'] = prediction_type
        session['prediction_result'] = prediction
        
        return jsonify({
            "success": True,
            "prediction": prediction,
            "type": prediction_type
        })
    except Exception as e:
        return jsonify({"error": f"生成预测失败: {str(e)}"}), 500

@app.route('/result')
def result_page():
    """页面3：显示预测结果"""
    prediction_type = session.get('prediction_type', 'career')
    prediction_result = session.get('prediction_result', [])
    bazi_data = session.get('bazi', {})
    birth_date = session.get('birth_date', '未知日期')
    
    if not prediction_result:
        # 如果没有预测结果，重定向到选择页面
        return render_template('select.html', bazi_data=bazi_data)
    
    return render_template('result.html', 
                          prediction_type=prediction_type,
                          prediction_result=prediction_result,
                          bazi_data=bazi_data,
                          birth_date=birth_date)


if __name__ == '__main__':
    app.run(debug=True, port=5000)