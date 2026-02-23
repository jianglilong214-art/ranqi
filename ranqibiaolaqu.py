# -*- coding: utf-8 -*-
"""
华发营销系统自动化 - 最终稳定版
流程：
Cookie 登录 → 锁定岗位 → 接口切换项目 → 进入问题客户管理 → 点搜索
"""

import json
import time
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# ================= 基础配置 =================
WORKBENCH_URL = "https://idm.huafagroup.com/h5-saas-mip-portal/main.html"
ROLE_DASHBOARD_URL = (
    "https://marketing.cnhuafas.com/sd/"
    "#/app/dashboard?userId=000101363&responsibilityId=00000004"
)
BLACKLIST_URL = (
    "https://marketing.cnhuafas.com/sd/"
    "#/app/customer/blackList/init"
)
COOKIE_FILE = "cookies.json"

# 上海华发海上都会（已确认真实参数）
PROJECT_SWITCH_MODEL = {
    "defaultProjectId": "00010827",
    "orgId": "1673",
    "saleOrgId": "1276"
}

# ================= 启动浏览器 =================
driver = webdriver.Chrome()
wait = WebDriverWait(driver, 30)

# ================= Cookie 登录工作台 =================
print("🍪 使用 Cookie 登录工作台...")
driver.get(WORKBENCH_URL)

with open(COOKIE_FILE, "r", encoding="utf-8") as f:
    cookies = json.load(f)

for c in cookies:
    c.pop("sameSite", None)
    driver.add_cookie(c)

driver.refresh()

wait.until(
    EC.presence_of_element_located(
        (By.XPATH, "//*[contains(text(),'工作台')]")
    )
)
print("✅ 已进入工作台")

# ================= 锁定岗位进入营销系统 =================
print("🚀 进入营销系统并锁定岗位...")
driver.get(ROLE_DASHBOARD_URL)
time.sleep(6)

assert "marketing.cnhuafas.com" in driver.current_url
print("🎯 已锁定岗位：4-1 城市公司市场部经理岗位")

# ================= 接口切换项目（关键核心） =================
print("🏗 正在通过接口切换项目：上海华发海上都会")

switch_payload = {
    "model": json.dumps(PROJECT_SWITCH_MODEL)
}

result = driver.execute_async_script("""
    const callback = arguments[arguments.length - 1];
    fetch('/sd/sap/account/project/switch', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify(arguments[0])
    })
    .then(r => r.json())
    .then(data => callback(data))
    .catch(err => callback({error: err.toString()}));
""", switch_payload)

print("📡 项目切换接口返回：", result)

# 等待前端上下文刷新
time.sleep(3)
print("✅ 项目切换请求已发送（以页面左上角显示为准）")

# ================= 进入问题客户管理 =================
print("📂 进入【问题客户管理】...")
driver.get(BLACKLIST_URL)

wait.until(lambda d: "blackList" in d.current_url)
time.sleep(3)

# ================= 点搜索按钮 =================
print("🔍 点击搜索按钮加载客户列表...")

search_btn = wait.until(
    EC.presence_of_element_located(
        (By.XPATH, "//button[contains(@ng-click,'callDetailSearchExt')]")
    )
)

driver.execute_script("arguments[0].click();", search_btn)
time.sleep(4)

print("🎉 已成功进入问题客户列表（数据可见）")

input("✅ 全流程完成，请确认左上角项目为【上海华发海上都会】，回车退出...")
driver.quit()
