# WebTest Automation Platform

一个面向软件测试学习者与初级 QA 工程师的自动化 Web 测试平台，使用 **Python、Playwright、Pytest、SQLite 和 Streamlit** 构建。

项目旨在将浏览器自动化、测试用例管理、测试执行、失败截图、HTML 测试报告、历史记录和可视化管理界面整合成一个完整的软件工具，而不是只提供零散的自动化脚本。

> **项目状态：全部 8 个计划阶段已完成（最终版本）。**
>
> 项目包含 Playwright 浏览器自动化、39 条 pytest 测试、80% 行覆盖率、HTML 测试报告与失败截图、SQLite 测试历史、Streamlit 五页管理界面，以及按运行归档的测试报告。
>
> 最后更新：2026-12-18

## 项目展示

![Dashboard 测试概览](docs/screenshots/dashboard.png)

Dashboard 展示测试用例总数、测试批次、通过率趋势、最近运行和测试用例状态。更多页面截图见[界面截图与示例报告](#界面截图与示例报告)，也可以直接查看[示例 HTML 测试报告](docs/sample-report.html)。

## 目录

- [项目展示](#项目展示)
- [项目简介](#项目简介)
- [功能概览](#功能概览)
- [测试目标站点](#测试目标站点)
- [技术栈](#技术栈)
- [已实现功能](#已实现功能)
- [界面截图与示例报告](#界面截图与示例报告)
- [系统架构](#系统架构)
- [项目结构](#项目结构)
- [环境要求与安装](#环境要求与安装)
- [启动 Streamlit 管理界面](#启动-streamlit-管理界面)
- [开发进度](#开发进度)
- [已知限制](#已知限制)
- [设计原则](#设计原则)
- [作者](#作者)

## 项目简介

WebTest Automation Platform 是一个基于 Python 的 Web 自动化测试项目。它的目标是把测试人员日常需要的操作串联成一套完整流程：

1. 访问并操作网页；
2. 执行自动化测试并判断结果；
3. 在失败时保存截图；
4. 生成并查看 HTML 测试报告；
5. 将测试记录保存到 SQLite；
6. 通过 Streamlit 管理测试用例、运行测试和查看历史结果。

项目面向正在学习 Python 与软件测试的学生、初级 QA 工程师，以及希望了解 Playwright 和 pytest 工程化实践的开发者。

与单一、脚本化的浏览器自动化示例不同，本项目采用清晰的分层结构，将页面操作、测试逻辑、报告生成、数据存储和界面展示分别放在独立模块中，以便后续维护和扩展。

## 功能概览

> 以下功能均已实现并通过测试；详细的使用和验证说明见[已实现功能](#已实现功能)。

### 1. 浏览器自动化

- 使用 Playwright 控制 Chromium 浏览器，自动打开指定 URL。
- 支持点击网页元素、填写输入框、提交表单等页面交互。
- 检查网页标题、指定文本是否存在、元素是否可见，以及页面是否正常加载。
- 支持配置页面超时时间，并捕获浏览器运行中的异常。
- 将常用页面操作封装到页面对象层，减少测试脚本中的重复代码。

### 2. 测试用例管理

- 每条测试用例至少包含：测试用例 ID、名称、功能模块、描述、测试步骤、预期结果、实际结果、测试状态和创建时间。
- 测试状态包括 `PASS`、`FAIL` 和 `SKIP`。
- 支持查看、添加、编辑和删除测试用例。

### 3. 自动化测试场景

覆盖以下四类 Web 测试场景：

- **首页测试**：网站能否正常打开、页面标题是否正确、关键页面元素是否存在。
- **登录测试**：正确账号能否登录、错误密码是否被拒绝、空用户名和空密码是否得到正确处理、登录成功后是否跳转到正确页面。
- **搜索测试**：搜索功能是否正常、结果是否符合预期、无结果时是否显示正确提示。
- **购物车测试**：商品能否加入购物车、数量是否正确、商品能否删除、总价是否正确。

当前业务测试使用公开练习站点 Practice Software Testing（Toolshop），不测试未经授权的商业网站。

### 4. HTML 测试报告

- 使用 pytest 和 pytest-html 生成 HTML 测试报告。
- 报告展示项目名称、测试开始和结束时间、测试总数、通过数、失败数、跳过数。
- 展示每条测试用例的执行结果、失败原因和截图路径。
- 为失败截图提供可查看的入口，方便定位测试问题。

### 5. 失败截图

- 测试失败时自动捕获当前浏览器页面。
- 截图保存到 `screenshots/` 目录。
- 文件名包含测试用例名称和时间信息。
- 截图路径与测试结果、数据库记录和 HTML 报告关联。

### 6. 测试历史记录

- 使用 SQLite 保存测试执行记录。
- 记录测试运行 ID、测试用例 ID、执行时间、测试状态、执行耗时、错误信息和截图路径。
- 支持查看历史记录，并比较不同测试批次的结果。

### 7. 可视化管理界面

Streamlit 提供以下页面：

- **Dashboard**：展示测试用例数、测试批次数、最近通过率、失败数量、通过率趋势和最近运行记录。
- **Test Cases**：查看、添加、编辑和删除测试用例。
- **Run Tests**：输入目标网站 URL、选择测试模块、开始执行测试并实时查看执行状态。
- **Test Reports**：查看历史测试运行、失败截图、批次对比并下载或预览 HTML 报告。
- **Settings**：配置界面默认 URL、浏览器无头模式和测试超时时间，查看凭据状态和数据文件位置。

## 测试目标站点

当前四类业务测试统一使用公开练习站点 [Practice Software Testing](https://practicesoftwaretesting.com/)（Toolshop v5.0）。

该站点是专门用于软件测试学习和练习的公开演示电商网站，具备本项目需要的功能：

- 首页和商品列表；
- 登录页面及公开演示账号；
- 商品搜索；
- 商品详情页、加入购物车和购物车页面。

默认测试站点地址集中定义在 `config/settings.py` 的 `BASE_URL` 中，并可通过 `WEBTEST_BASE_URL` 环境变量覆盖。站点版本或页面结构调整后，页面对象中的选择器和测试预期需要同步维护。

## 技术栈

| 技术 | 当前使用版本 | 用途 |
|---|---:|---|
| Python | 3.14.6 | 核心开发语言 |
| Playwright | 1.66.0 | 浏览器自动化 |
| Chromium（Chrome for Testing） | 160.0.8195.19 | 自动化测试目标浏览器 |
| pytest | 9.2.0 | 测试执行与管理 |
| pytest-html | 4.2.0 | HTML 测试报告 |
| coverage / pytest-cov | 7.18.0 / 7.1.0 | 测试覆盖率统计 |
| Streamlit | 1.68.0 | 用户操作界面 |
| Pandas | 3.1.2 | 界面表格、统计图表数据处理 |
| python-dotenv | 1.2.4 | 读取本地 `.env` 配置 |
| SQLite | Python 标准库 `sqlite3` | 测试记录数据库 |
| Git / GitHub | Git 2.55.0 | 版本控制与项目托管 |

主要依赖的版本已固定在 [requirements.txt](requirements.txt) 中，以便复现开发环境。当前已验证的开发环境为 **Windows 11 + Python 3.14.6**。

## 已实现功能

### 浏览器管理模块

当前已实现 `core/browser_manager.py`。它在 Playwright 的基础上封装了浏览器生命周期和常用页面操作：

- 启动和关闭 Chromium，支持使用 `with` 上下文管理器自动清理资源。
- 打开 URL、等待 DOM 加载，并支持设置页面导航和元素操作超时时间。
- 点击元素、填写输入框、提交表单和读取元素文本。
- 保存当前页面截图，用于测试失败时附加到报告中。
- 检查页面标题、页面是否加载、指定文本是否存在以及元素是否可见。
- 文本检查会等待并匹配可见元素，忽略隐藏的同名文本，避免页面中存在隐藏重复节点时产生误判。
- 将 Playwright 的底层异常转换为统一的 `BrowserManagerError`。
- 提供 `page` 属性，方便后续页面对象层和测试代码进行更高级的 Playwright 操作。

使用示例：

```python
from core.browser_manager import BrowserManager

with BrowserManager(headless=True, timeout_ms=10_000) as browser:
    browser.open_page("https://practicesoftwaretesting.com/")
    assert "Practice Software Testing" in browser.get_title()
    assert browser.is_visible("#search-query")
```

该模块已使用本地交互页面和当前测试站点 Practice Software Testing 进行实际验证，覆盖输入、点击、表单提交、页面文本和元素检查、错误处理以及关闭后的资源保护。

### 浏览器自动化测试

已添加第一组 pytest 测试及相关资源：

- `tests/conftest.py`：为每个测试创建独立的 Chromium 浏览器，并在测试结束后关闭。
- `tests/fixtures/smoke_page.html`：用于验证页面交互的本地测试页面。
- `tests/test_browser_manager.py`：包含 5 条本地测试，覆盖页面检查、页面交互、异常处理、隐藏重复文本和截图保存。

这些浏览器层测试不依赖外部网站；真实站点验证由首页测试承担。运行方式与最新结果见[运行自动化测试](#运行自动化测试)。

### 页面对象层与首页测试

已添加页面对象层和首页测试：

- `config/settings.py`：集中配置默认测试站点、页面超时时间、无界面模式、报告和截图目录以及 SQLite 数据库路径。
- `pages/base_page.py`：封装页面对象公共的 URL 拼接、打开页面、读取标题和加载状态检查。
- `pages/home_page.py`：封装首页搜索框、登录入口和商品列表检查。
- `tests/test_homepage.py`：包含 2 条首页测试，验证 HTTP 200、页面标题、加载状态、搜索框、登录入口和商品列表。

### 登录页面对象与登录测试

已添加登录页面对象和 5 条登录测试：

- `pages/login_page.py`：封装邮箱、密码输入、登录提交、就绪检查和错误提示读取。
- `tests/test_login.py`：覆盖正确登录、登录后跳转、错误密码、空用户名和空密码。
- 演示账号凭据通过本地 `.env` 或环境变量提供，测试代码和仓库中不包含密码。

`python-dotenv` 会在测试启动时加载项目根目录的 `.env`。未配置凭据时，依赖有效演示账号的 3 条登录测试会被跳过。

### 搜索页面对象与搜索测试

已添加搜索页面对象和 2 条搜索测试：

- `pages/search_page.py`：继承 HomePage，封装关键词输入、提交搜索、读取结果名称和检查无结果提示。
- `tests/test_search.py`：验证搜索 `Pliers` 返回 4 个匹配商品，以及无匹配时显示 `No products found`。
- 搜索测试会先等待初始商品列表加载完成，再提交关键词；结果数量使用 Playwright 的 `expect` 自动重试等待。

### 商品详情与购物车测试

已添加商品详情页面对象、购物车页面对象和 2 条购物车测试：

- `pages/product_page.py`：封装商品详情页的商品名称读取和加入购物车操作。
- `pages/cart_page.py`：封装商品数量、单价、行小计、购物车总价、空购物车提示和删除商品操作。
- `tests/test_cart.py`：验证添加商品、数量从 1 改为 2 后总价正确，以及删除后购物车为空。
- 测试会从首页获取第一个商品的详情链接，不硬编码商品 ID。

至此，首页、登录、搜索和购物车四类业务测试全部完成。目前项目共有 39 条 pytest 测试。运行方式见[运行自动化测试](#运行自动化测试)。

### HTML 测试报告与失败截图

已集成 pytest-html 测试报告和失败截图机制：

- `pytest.ini` 让每次 pytest 运行自动生成 `reports/report.html`，并启用 `--self-contained-html` 生成独立报告文件。
- 根目录 `conftest.py` 实现报告和测试历史钩子：设置报告标题与测试时间摘要，在测试执行时写入 SQLite，并在报告生成后归档本次报告。
- `core/report_manager.py` 负责失败截图的文件命名、路径处理和报告附加内容。
- 测试失败时，当前浏览器页面会保存到 `screenshots/`，文件名包含测试名称和时间戳。
- 截图路径写入失败测试的报告日志，同时图片以 base64 嵌入报告，可在报告中直接点击查看。
- pytest-html 默认展示测试总数、通过/失败/跳过数量、每条测试结果、耗时和失败原因。
- 每次运行结束后，报告会归档到 `reports/archive/<运行 ID>.html`，SQLite 中该运行的报告路径也会更新。

已使用临时失败测试验证：失败截图会真实生成，失败原因、截图路径和内嵌图片都会出现在报告中。验证后已删除临时测试和临时截图。

### SQLite 测试历史

已实现基于 SQLite 的测试历史记录：

- 数据库文件：`data/webtest.db`。
- `database/models.py`：定义 `TestCase`、`TestRun`、`TestResult`、`RunSummary`、`TestComparison` 数据模型。
- `database/db_manager.py`：提供测试用例增删改查、测试运行创建与结束、结果写入、运行汇总、历史查询和批次比较。
- 每次 pytest 运行都会自动创建一条测试运行记录，保存开始时间、结束时间、目标站点和报告路径。
- 每条测试会自动登记为测试用例（按 pytest nodeid 去重），并保存状态、耗时、错误信息、截图路径和执行时间。
- `tests/test_database.py`：包含 6 条测试，覆盖空库初始化、测试用例 CRUD、级联删除、输入校验、运行汇总和批次比较。
- 测试用例的 `status` 和 `actual_result` 保存最近一次执行结果。
- `compare_runs()` 可以比较两次运行中同一用例的状态和耗时变化。
- 自动登记的用例名称来自测试函数文档字符串，执行步骤记录为 pytest nodeid；这些信息可以在 Test Cases 页面中编辑。
- 数据层已经接入 Test Cases、Test Reports 和 Run Tests 页面，测试用例管理、历史对比和界面执行均已可用。

查询最近运行记录示例：

```python
from database import DatabaseManager

db = DatabaseManager()
for run in db.list_run_summaries(limit=5):
    print(run.id, run.total, run.passed, run.failed, run.skipped)
```

最终回归中，连续两次完整运行各写入 39 条结果且均为 39/39 通过；`compare_runs()` 返回了 39 条用例对比。测试失败场景也使用临时失败测试验证过，确认历史记录会保存错误信息和真实截图路径，验证后已清理探测数据。

### Streamlit 管理界面

已实现完整的 Streamlit 管理界面，入口为 `dashboard/app.py`，也可以通过根目录 `main.py` 启动。

界面包含五个页面：

| 页面 | 主要功能 |
|---|---|
| Dashboard | 展示测试用例数、测试批次数、最近通过率、最近失败数、通过率趋势、最近运行列表和用例状态分布 |
| Test Cases | 查看和筛选测试用例，新增、编辑、删除用例；删除时会提示同时删除历史结果 |
| Run Tests | 选择 pytest 模块和目标 URL，实时显示执行日志，完成后展示统计结果与运行 ID |
| Test Reports | 查看每次运行的结果、耗时和错误信息；查看失败截图；比较两个批次；下载或预览归档 HTML 报告 |
| Settings | 修改界面默认 URL、无头模式和超时时间；查看凭据配置状态、数据文件位置和环境默认值 |

主要实现文件：

- `dashboard/app.py`：页面配置、侧边栏导航和页面分发。
- `dashboard/views/`：五个页面的渲染逻辑。
- `dashboard/ui_helpers.py`：时间、耗时、状态、路径和提示信息的公共格式化函数。
- `core/test_runner.py`：在独立子进程中运行 pytest，通过回调实时返回控制台输出。
- `config/user_settings.py`：保存和读取界面本地设置。
- `main.py`：启动 Streamlit 应用的命令行入口。

运行测试时：

- 使用 `WEBTEST_RUN_ID`、`WEBTEST_BASE_URL`、`WEBTEST_HEADLESS` 和 `WEBTEST_TIMEOUT_MS` 为本次子进程传递参数。
- 测试结果自动写入 SQLite，运行结束后 HTML 报告归档为 `reports/archive/<运行 ID>.html`。
- 界面设置保存在 `data/user_settings.json`，该文件被 Git 忽略，只影响从界面发起的测试运行。

已使用真实 Chromium 浏览器和 Playwright 对界面进行验证，包括新增、编辑、删除测试用例；选择模块并实时运行测试；查看历史结果和批次对比；预览 HTML 报告；查看失败原因和失败截图；保存和恢复 Settings 设置。验证过程中产生的临时用例、探测测试和历史数据均已清理，并重新执行了完整回归测试。

### 错误处理与测试覆盖率

Phase 7 重点补充了稳定性、错误处理和测试覆盖：

- 修复 `BrowserManager.has_text()`：先过滤可见元素再等待，避免页面存在隐藏同名文本时出现误判；新增隐藏文本和可见重复文本的自动化测试。
- `TestRunner` 处理空模块、未知模块、缺失文件、非法 URL、非法超时、子进程启动失败和输出回调异常；启动失败转换为 `TestRunnerError`，回调异常时终止子进程并关闭输出流。
- `UserSettings` 校验 URL、布尔值、整数范围和类型，使用临时文件替换方式保存；损坏或非法设置文件会回退到环境默认值。
- 数据库删除测试用例时通过外键级联清理历史结果，并增加了自动化测试。
- Streamlit 主入口增加了页面级异常边界；报告预览只允许读取项目 `reports/` 目录内的文件。

当前 39 条测试的分布：

| 测试文件 | 数量 | 覆盖重点 |
|---|---:|---|
| `tests/test_browser_manager.py` | 5 | 本地页面交互、隐藏文本过滤、截图和异常 |
| `tests/test_cart.py` | 2 | 商品加购、数量更新、总价和删除 |
| `tests/test_dashboard.py` | 1 | 五个 Streamlit 页面的加载冒烟验证 |
| `tests/test_database.py` | 6 | 数据模型、CRUD、级联删除、运行汇总和批次比较 |
| `tests/test_homepage.py` | 2 | 首页加载和关键元素 |
| `tests/test_login.py` | 5 | 成功/失败登录和表单校验 |
| `tests/test_report_manager.py` | 3 | 报告摘要、路径处理和失败截图附件 |
| `tests/test_search.py` | 2 | 搜索结果和空结果 |
| `tests/test_test_runner.py` | 7 | 命令构建、环境传参、日志回调和错误处理 |
| `tests/test_ui_helpers.py` | 2 | 时间、耗时、错误摘要和路径格式化 |
| `tests/test_user_settings.py` | 4 | 设置读写、校验、损坏文件回退 |

覆盖率测试命令：

```powershell
python -m pytest --cov=config --cov=core --cov=database --cov=dashboard --cov-report=term-missing
```

最终测量结果：

- `39 passed in 56.05s`
- 整体行覆盖率 **80%**（共 1085 条语句，212 条未覆盖）
- 关键模块覆盖率：`core/report_manager.py` 100%、`core/test_runner.py` 99%、`config/user_settings.py` 98%、`database/db_manager.py` 94%、`dashboard/ui_helpers.py` 89%、`dashboard/views/overview.py` 93%。
- AppTest 冒烟测试主要验证五个页面能否加载；Test Cases 的增删改、Run Tests 的真实执行和 HTML 报告预览已通过 Playwright 真实浏览器流程验证，因此这些页面的行覆盖率不能完全代表已进行的手工交互验证。

清理测试数据后，连续执行两次最终回归：

```text
39 passed in 57.16s
39 passed in 54.53s
```

当前本地 SQLite 中保存两次干净的 39/39 运行、39 个自动登记测试用例和两份归档 HTML 报告。Practice Software Testing 是公开外部站点，偶尔可能响应较慢；如果出现页面超时，可以在 Settings 中增大超时时间，或在环境中设置 `WEBTEST_TIMEOUT_MS`。

## 界面截图与示例报告

以下截图均来自最终代码和最终本地数据（2 次完整运行，每次 39/39 通过）下的真实 Streamlit 界面。

| Test Cases | Run Tests |
|---|---|
| ![Test Cases 页面](docs/screenshots/test-cases.png) | ![Run Tests 页面](docs/screenshots/run-tests.png) |
| **Test Reports** | **批次对比** |
| ![Test Reports 页面](docs/screenshots/test-reports.png) | ![批次对比页面](docs/screenshots/batch-comparison.png) |
| **HTML 报告预览** | **Settings** |
| ![HTML 报告预览](docs/screenshots/report-preview.png) | ![Settings 页面](docs/screenshots/settings.png) |

### 示例 HTML 测试报告

[打开示例 HTML 测试报告](docs/sample-report.html)

该报告来自最终 39 条测试的完整运行，由 pytest-html 生成，为自包含 HTML 文件，包含项目摘要、开始/结束时间、环境信息、通过统计和测试用例结果。GitHub 文件页面可能以源码形式显示 HTML；克隆仓库或下载文件后，用浏览器打开查看效果最佳。

## 系统架构

```mermaid
flowchart TD
    UI["Streamlit 管理界面"] --> Runner["测试执行器<br/>core/test_runner.py"]
    Runner --> Suite["pytest 测试套件"]
    Suite --> Pages["页面对象层"]
    Pages --> Browser["Playwright + Chromium"]
    Suite --> Report["报告处理器<br/>pytest-html + conftest.py"]
    Suite --> DB[("SQLite 测试记录<br/>data/webtest.db")]
    Report --> HTML["HTML 报告<br/>reports/report.html"]
    Report --> Archive["按运行归档报告<br/>reports/archive/"]
    Report --> Shots["失败截图<br/>screenshots/"]
    DB --> UI
    Archive --> UI
    Shots --> UI
```

各模块的职责如下：

- `dashboard/`：Streamlit 管理界面，入口为 `app.py`，页面实现位于 `views/`。
- `core/`：浏览器管理、测试子进程执行和报告管理逻辑。
- `pages/`：页面对象层，封装页面元素定位和交互操作。
- `tests/`：pytest 测试用例和测试配置。
- `database/`：SQLite 数据库访问和测试记录模型。
- `config/`：默认测试参数、环境变量覆盖和界面本地设置。
- `utils/`：后续扩展预留的通用辅助函数。
- `reports/`、`screenshots/`、`data/`：运行过程中生成的报告、归档报告、截图和数据库文件。

> 以上为当前实现的主要模块；`utils/` 等为后续扩展预留。

## 项目结构

当前仓库已经包含 Streamlit 管理界面、启动入口、测试执行器、界面设置模块、自动化测试、界面截图和示例报告，以及根目录下的 pytest 报告与历史钩子、`.env.example`、`config/` 配置、`core/` 浏览器与报告管理模块、`pages/` 页面对象层和 `database/` 数据访问层。下面的目录树同时展示当前结构和后续扩展预留结构，尚未创建的文件属于可选的后续方向：

```text
WebTest-Automation-Platform/
├── .gitignore
├── .env.example
├── README.md
├── requirements.txt
├── main.py
├── pytest.ini
├── conftest.py
├── config/
│   ├── __init__.py
│   ├── settings.py
│   └── user_settings.py
├── core/
│   ├── __init__.py
│   ├── browser_manager.py
│   ├── test_runner.py
│   └── report_manager.py
├── pages/
│   ├── __init__.py
│   ├── base_page.py
│   ├── home_page.py
│   ├── login_page.py
│   ├── search_page.py
│   ├── product_page.py
│   └── cart_page.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── fixtures/
│   │   └── smoke_page.html
│   ├── test_browser_manager.py
│   ├── test_cart.py
│   ├── test_dashboard.py
│   ├── test_database.py
│   ├── test_homepage.py
│   ├── test_login.py
│   ├── test_report_manager.py
│   ├── test_search.py
│   ├── test_test_runner.py
│   ├── test_ui_helpers.py
│   └── test_user_settings.py
├── database/
│   ├── __init__.py
│   ├── db_manager.py
│   └── models.py
├── dashboard/
│   ├── __init__.py
│   ├── app.py
│   ├── ui_helpers.py
│   └── views/
│       ├── __init__.py
│       ├── overview.py
│       ├── test_cases.py
│       ├── run_tests.py
│       ├── test_reports.py
│       └── settings_page.py
├── docs/
│   ├── sample-report.html
│   └── screenshots/
│       ├── batch-comparison.png
│       ├── dashboard.png
│       ├── report-preview.png
│       ├── run-tests.png
│       ├── settings.png
│       ├── test-cases.png
│       └── test-reports.png
├── utils/
│   ├── __init__.py
│   └── helpers.py
├── reports/
│   ├── .gitkeep
│   └── archive/
├── screenshots/
│   └── .gitkeep
└── data/
    └── .gitkeep
```

## 环境要求与安装

### 环境要求

- Windows 11（当前开发与验证环境）
- Python 3.14.6
- Git
- 能够访问 PyPI 和 Playwright 浏览器下载源
- 能够访问所选用的测试网站
- 一个 Practice Software Testing 公开演示账号（仅完整运行登录测试时使用）

### 安装步骤

在 PowerShell 中执行：

```powershell
git clone https://github.com/lifel0ng/WebTest-Automation-Platform.git
cd WebTest-Automation-Platform
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m playwright install chromium
```

激活成功后，命令行提示符前会出现 `(.venv)`。

注意：

- 如果系统提示找不到 `python`，请确认 Python 和 `py` 启动器已正确安装。
- 如果 `python` 被 Windows 应用商店的占位程序接管，创建虚拟环境时应使用 `py -3.14 -m venv .venv`。激活虚拟环境后，`python` 会指向项目自己的解释器。
- 如果 PowerShell 阻止运行激活脚本，可以直接使用 `.venv\Scripts\python.exe -m pip install -r requirements.txt`，或者调整当前用户的执行策略。

Chromium 浏览器会安装到当前用户的 Playwright 浏览器缓存目录（Windows 默认位于 `%LOCALAPPDATA%\ms-playwright`），不会进入项目目录或 Git 仓库。

如果官方浏览器下载地址连接失败或长时间停留在 0%，可以在当前 PowerShell 会话中临时设置国内镜像后重试：

```powershell
$env:PLAYWRIGHT_DOWNLOAD_HOST = "https://cdn.npmmirror.com/binaries/playwright"
python -m playwright install chromium
```

该镜像为第三方源；官方网络可用时建议优先使用官方下载地址。

### 当前阶段的环境验证

在虚拟环境激活后，可以执行：

```powershell
python -c "import playwright, pytest, pytest_html, streamlit, dotenv; print('Dependencies OK')"
```

预期输出：

```text
Dependencies OK
```

此外，以下环境项已经过实际验证：

- Chromium 160.0.8195.19 可以正常启动并渲染本地测试页面。
- Chromium 可以访问当前测试站点 `https://practicesoftwaretesting.com/`，返回 HTTP 200，页面标题包含 `Practice Software Testing` 和 `Toolshop`。

当前项目已经完成依赖安装与导入验证、Chromium 安装与浏览器启动验证，并具备 39 条 pytest 自动化测试，覆盖浏览器层、首页、登录、搜索、购物车、数据库层、测试执行器、界面辅助逻辑和 Streamlit 页面加载。完整测试、覆盖率测试和真实界面验证均已通过。

### 配置登录测试账号

登录测试需要 Practice Software Testing 的公开演示账号。演示账号可在[官方文档](https://testsmith-io.github.io/practice-software-testing/#/)中查看，但不要把凭据写入测试代码。

将 `.env.example` 复制为 `.env`：

```powershell
Copy-Item .env.example .env
```

然后在 `.env` 中填写：

```text
WEBTEST_USER_EMAIL=你的演示账号邮箱
WEBTEST_USER_PASSWORD=你的演示账号密码
```

`.env` 已被 `.gitignore` 忽略，不会提交到 Git。未配置这两个变量时，依赖有效演示账号的 3 条登录测试会被跳过。

### 运行自动化测试

在虚拟环境激活后，在项目根目录执行：

```powershell
python -m pytest -v
```

当前共有 39 条测试。配置好本地 `.env` 后，正常结果的末尾为：

```text
39 passed
```

测试包含本地交互页面、浏览器层检查、数据库层检查以及 Practice Software Testing 的首页、登录、搜索和购物车测试，因此完整运行需要能够访问该站点。未配置演示账号时，3 条依赖有效凭据的登录测试会被跳过。

每次运行测试都会自动生成 HTML 测试报告：

- 报告文件：`reports/report.html`
- 失败截图目录：`screenshots/`
- 每次运行还会把报告归档到 `reports/archive/<运行 ID>.html`。
- 报告可直接在浏览器中打开；截图已嵌入报告，同时记录截图路径。
- 测试运行和结果会自动写入 SQLite 数据库 `data/webtest.db`，该文件不会提交到 Git。

在 PowerShell 中可以执行以下命令打开最新报告：

```powershell
Start-Process reports\report.html
```

### 启动 Streamlit 管理界面

在虚拟环境激活后，在项目根目录执行：

```powershell
python main.py
```

也可以直接执行：

```powershell
streamlit run dashboard/app.py
```

终端会显示访问地址，默认通常为 `http://localhost:8501`。打开浏览器后，可以在侧边栏切换 Dashboard、Test Cases、Run Tests、Test Reports 和 Settings。

说明：

- Run Tests 默认选择首页、登录、搜索和购物车四个业务模块，也可以选择浏览器基础或数据库模块。
- 界面发起的测试会在独立子进程中运行，控制台日志实时显示在页面中。
- Settings 页面的默认 URL、无头模式和超时时间保存在 `data/user_settings.json`，只影响从界面发起的测试。
- 也可以通过环境变量 `WEBTEST_BASE_URL`、`WEBTEST_HEADLESS` 和 `WEBTEST_TIMEOUT_MS` 覆盖手动运行 pytest 时的默认参数。
- 如果 8501 端口被占用，可以执行 `python main.py --server.port 8502`。

## 开发进度

### 已完成阶段

- [x] Phase 1：环境搭建（Windows 环境、虚拟环境、依赖、Chromium 和 Git/GitHub）
- [x] Phase 2：浏览器自动化（BrowserManager、基础页面操作和浏览器层 pytest 测试）
- [x] Phase 3：业务自动化测试（页面对象层及首页、登录、搜索、购物车测试）
- [x] Phase 4：测试报告与失败截图（pytest-html、报告摘要、失败截图关联）
- [x] Phase 5：SQLite 测试历史（数据模型、DatabaseManager、自动记录和批次比较）
- [x] Phase 6：Streamlit 管理界面（Dashboard、用例管理、实时执行、报告查看、批次对比和设置）
- [x] Phase 7：错误处理、测试覆盖率与完整回归（39 条测试、80% 行覆盖率）
- [x] Phase 8：最终文档、界面截图、示例测试报告和 GitHub 展示整理

全部 8 个计划阶段已完成。

### 后续可扩展方向（可选）

- 接入 GitHub Actions，自动执行回归测试并发布覆盖率报告。
- 增加 API 测试、更多浏览器兼容性测试和视觉回归测试。
- 为 Streamlit 界面增加多用户、登录权限和运行历史清理功能。
- 增加测试运行趋势、模块维度和失败原因的更多可视化分析。

## 已知限制

- 业务测试针对 Practice Software Testing 的页面结构，切换到其他站点时需要同步调整页面对象和选择器。
- 登录测试需要本地 `.env` 中的演示账号；未配置时依赖有效账号的测试会被跳过。
- 公开练习站点可能出现网络波动；可在 Settings 或 `WEBTEST_TIMEOUT_MS` 中调整超时。
- Streamlit 界面定位为本地作品集工具，默认不包含用户登录和多用户权限控制。
- 手动新增的测试用例用于管理和记录，不会自动生成 pytest 可执行代码；自动化执行由 `tests/` 中的 pytest 模块完成。
- 覆盖率统计范围为 `config/`、`core/`、`database/` 和 `dashboard/` 的 Python 代码；界面交互另通过 AppTest 冒烟测试和真实浏览器流程验证。

## 设计原则

- **真实执行**：测试状态、报告内容和截图都必须来自实际运行，不使用虚构结果填充报告。
- **安全合规**：只测试公开练习网站或已获得授权的站点；不提交真实密码、API Key 等敏感信息。
- **凭据隔离**：登录测试凭据只从本地 `.env` 或环境变量读取，仓库只提交 `.env.example`。
- **界面安全**：Settings 页面只显示凭据是否已配置，不显示具体值；报告预览只加载项目 `reports/` 目录内的文件。
- **分层设计**：页面对象、测试逻辑、浏览器管理、测试执行、报告、数据库和界面各自职责清晰。
- **可复现安装**：依赖版本固定在 `requirements.txt` 中。
- **版本控制规范**：`.venv/`、`.env`、本地数据库、界面设置、运行时报告和截图不提交到 Git。
- **阶段验证**：每个阶段先通过本地验证，再提交和推送；GitHub 提交历史用于记录真实开发进度。

## 作者

- GitHub：[@lifel0ng](https://github.com/lifel0ng)
- 项目仓库：[WebTest-Automation-Platform](https://github.com/lifel0ng/WebTest-Automation-Platform)

本项目是个人学习与求职作品集项目，当前版本已完成全部计划阶段。
