from datetime import datetime  # 直接导入 datetime 类
import sys
import os
import requests
# 当前文件：d:\python\AI大模型RAG与智能体开发\Agent小项目\agent\tools\agent_tools.py
# 向上两级：d:\python\AI大模型RAG与智能体开发\Agent小项目\

# 获取当前文件所在目录
current_dir = os.path.dirname(os.path.abspath(__file__))  # agent/tools
# 向上到 agent 目录
agent_dir = os.path.dirname(current_dir)  # agent
# 再向上到项目根目录
project_root = os.path.dirname(agent_dir)  # 项目根目录

# 添加项目根目录到 sys.path
if project_root not in sys.path:
    sys.path.insert(0, project_root)
from utils.logger_handler import logger
from langchain_core.tools import tool
from rag.rag_service import RagSummarizeService
import random
from utils.config_handler import agent_conf
from utils.path_tool import get_abs_path

rag = RagSummarizeService()

user_ids = ["1001", "1002", "1003", "1004", "1005", "1006", "1007", "1008", "1009", "1010",]
month_arr = ["2025-01", "2025-02", "2025-03", "2025-04", "2025-05", "2025-06",
             "2025-07", "2025-08", "2025-09", "2025-10", "2025-11", "2025-12", ]

external_data = {}

AMAP_KEY = "477975fbba4e5e34d5157ae11186475d"

@tool(description="从向量存储中检索参考资料")
def rag_summarize(query: str) -> str:
    return rag.rag_summarize(query)


@tool(description="获取指定城市的天气预报，以消息字符串形式返回")
def get_weather(city: str) -> str:
    """
    查询指定城市的天气情况。
    参数 city: 城市名称，如 '南昌市'、'九江市'。
    """
    # 1. 获取城市的 adcode
    geo_url = f"https://restapi.amap.com/v3/geocode/geo?address={city}&key={AMAP_KEY}"
    try:
        geo_resp = requests.get(geo_url, timeout=5).json()
        if not (geo_resp['status'] == '1' and geo_resp['geocodes']):
            return f"抱歉，未能识别城市名称：{city}。"
        
        adcode = geo_resp['geocodes'][0]['adcode']
        city_full_name = geo_resp['geocodes'][0]['formatted_address']

        # 2. 查询天气预报 (extensions=all)
        # 注意：这里我们统一查预报，因为旅游规划通常看未来的天气
        weather_url = f"https://restapi.amap.com/v3/weather/weatherInfo?city={adcode}&key={AMAP_KEY}&extensions=all"
        w_resp = requests.get(weather_url, timeout=5).json()
        
        # 3. 解析字段（注意：extensions=all 对应的是 forecasts 字段，而不是 lives）
        if w_resp['status'] == '1' and w_resp.get('forecasts'):
            forecast_data = w_resp['forecasts'][0]
            casts = forecast_data.get('casts', [])
            
            if not casts:
                return f"未能获取到 {city_full_name} 的具体预报信息。"

            # 提取前三天的天气概况
            report_msg = f"【{city_full_name}出行天气参考】\n"
            report_msg += f"数据发布时间：{forecast_data['reporttime']}\n"
            
            for cast in casts[:3]:  # 只取前3天，避免信息过载
                date_str = cast['date']
                weather = cast['dayweather']
                temp_range = f"{cast['nighttemp']}℃ ~ {cast['daytemp']}℃"
                report_msg += f"- {date_str}: {weather}, 温度 {temp_range}\n"
            
            return report_msg
            
        return f"接口返回异常，未能获取 {city} 的天气数据。"

    except Exception as e:
        return f"天气服务调用失败: {str(e)}"

@tool(description="获取用户所在城市的名称，以纯字符串形式返回")
def get_user_location() -> str:
    return random.choice(["南昌", "上饶", "婺源"])


@tool(description="获取用户的ID，以纯字符串形式返回")
def get_user_id() -> str:
    return random.choice(user_ids)


@tool(description="获取当前日期，以纯字符串形式返回")
def get_current_month() -> str:
    """获取当前的日期和时间，用于确定旅游计划的相对时间点。"""
    now = datetime.now()
    # 格式化输出：2026年03月27日 星期五
    weekdays = ["星期一", "星期二", "星期三", "星期四", "星期五", "星期六", "星期日"]
    current_date = now.strftime("%Y年%m月%d日")
    weekday = weekdays[now.weekday()]
    return f"今天是：{current_date} {weekday}"


def generate_external_data():
    """
    {
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        "user_id": {
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            "month" : {"特征": xxx, "效率": xxx, ...}
            ...
        },
        ...
    }
    :return:
    """
    if not external_data:
        external_data_path = get_abs_path(agent_conf["external_data_path"])

        if not os.path.exists(external_data_path):
            raise FileNotFoundError(f"外部数据文件{external_data_path}不存在")

        with open(external_data_path, "r", encoding="utf-8") as f:
            for line in f.readlines()[1:]:
                arr: list[str] = line.strip().split(",")

                user_id: str = arr[0].replace('"', "")
                feature: str = arr[1].replace('"', "")
                efficiency: str = arr[2].replace('"', "")
                consumables: str = arr[3].replace('"', "")
                comparison: str = arr[4].replace('"', "")
                time: str = arr[5].replace('"', "")

                if user_id not in external_data:
                    external_data[user_id] = {}

                external_data[user_id][time] = {
                    "特征": feature,
                    "效率": efficiency,
                    "耗材": consumables,
                    "对比": comparison,
                }


@tool(description="从外部系统中获取指定用户在指定月份的使用记录，以纯字符串形式返回， 如果未检索到返回空字符串")
def fetch_external_data(user_id: str, month: str) -> str:
    generate_external_data()

    try:
        return external_data[user_id][month]
    except KeyError:
        logger.warning(f"[fetch_external_data]未能检索到用户：{user_id}在{month}的使用记录数据")
        return ""


@tool(description="无入参，无返回值，调用后触发中间件自动为报告生成的场景动态注入上下文信息，为后续提示词切换提供上下文信息")
def fill_context_for_report():
    return "fill_context_for_report已调用"


