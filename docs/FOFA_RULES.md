# FOFA 内置规则与分类 / Bundled rule reference

规则快照 / Snapshot: **2026-12-26** · **1909 条产品规则 / 166 个官网分类** · **5 条高危漏洞暴露面规则**。

产品规则保留官网规则目录返回的原始查询表达式，并标注确认日期。`verified` 表示该查询与对应日期的官网目录样本一致；`legacy` 是旧版兼容映射，未在当前快照中确认。官网分类另有 1 个旧分类（IPS）保留用于兼容。本参考集不等于 FOFA 全站规则总量。

Product rules keep the query expressions returned by the official library, with their confirmation date. `verified` means the query matched the official catalog sample on that date; `legacy` mappings are retained for compatibility and were not confirmed in the current snapshot. This is a local reference set, not a full FOFA mirror.

高危漏洞规则用于按名称或 CVE 快速定位暴露面。NemesIIS 采用 FOFA 官方专题查询；Xinference、LiteLLM 采用 FOFA 首页热搜公布的查询；PHP2Shell 按公开受影响版本范围枚举 `product.version`；MongoDB 复用现有产品规则。命中只代表产品或版本暴露面，不代表漏洞已确认；请以官方公告为准并结合授权范围复核。

High-risk rules are exposure queries only: NemesIIS comes from its official FOFA topic, the Xinference and LiteLLM queries come from the FOFA homepage hot-search entries, PHP2Shell enumerates the published affected `product.version` values, and MongoDB reuses the existing product rule. A hit is not a confirmed vulnerability.

## 高危漏洞暴露面规则 / High-risk exposure rules

| 名称 / Name | CVE | 严重度 / Severity | 确认日期 / Checked | 来源 / Source | 说明 / Note |
|---|---|---|---|---|---|
| PHP2Shell | CVE-2026-109618, CVE-2026-109619 | critical (CVSS 9.2) | 2026-12-26 | [https://nvd.nist.gov/vuln/detail/CVE-2026-109618](https://nvd.nist.gov/vuln/detail/CVE-2026-109618) | 按受影响版本枚举的暴露面查询（PHP 8.2.0–8.5.11 各分支的未修复版本）；只说明版本暴露面，不能确认漏洞存在。修复版本：8.2.35 / 8.3.36 / 8.4.27 / 8.5.12。 精确查询需商业版及以上，低等级使用 fallback_query。 |
| NemesIIS | CVE-2026-142748 | critical (CVSS 9.8) | 2026-12-26 | [https://fofa.info/nemesiis-hotspot](https://fofa.info/nemesiis-hotspot) | FOFA 官方专题原始查询，定位 IIS + ASP.NET 暴露面；全部命中不等于均可被利用。2026-12-08 披露，2026-12 补丁日修复。 |
| Xinference 远程代码执行 | CVE-2026-61539 | critical (CVSS 10.0) | 2026-12-26 | [https://nvd.nist.gov/vuln/detail/CVE-2026-61539](https://nvd.nist.gov/vuln/detail/CVE-2026-61539) | FOFA 首页热搜官方查询，仅定位 Xinference 产品暴露面，未按受影响版本过滤。关联 CVE-2026-61539（NVD CVSS 3.1 10.0，Llama3 工具调用解析不安全 eval）。 |
| LiteLLM 高危漏洞 | CVE-2026-37004, CVE-2026-145676 | critical (CVSS 9.8) | 2026-12-26 | [https://nvd.nist.gov/vuln/detail/CVE-2026-37004](https://nvd.nist.gov/vuln/detail/CVE-2026-37004) | FOFA 首页热搜官方查询，仅定位 LiteLLM 产品暴露面，未按受影响版本过滤。关联 CVE-2026-37004（NVD CVSS 3.1 9.8，模板注入到 RCE）与 CVE-2026-145676（NVD CVSS 4.0 8.6，认证绕过）。 |
| MongoDB 高危漏洞 | CVE-2026-118383 | critical (CVSS 10.0) | 2026-12-26 | [https://nvd.nist.gov/vuln/detail/CVE-2026-118383](https://nvd.nist.gov/vuln/detail/CVE-2026-118383) | 复用 FOFA 产品规则定位 MongoDB 服务，未按版本过滤；需结合副本集角色与版本复核。关联 CVE-2026-118383（NVD CVSS 3.1 10.0 / CVSS 4.0 9.5，副本集成员未授权释放后使用）。 |

### 查询语句 / Queries

**PHP2Shell** — CVE-2026-109618, CVE-2026-109619

```text
app="php" && (product.version="8.2.0" || product.version="8.2.1" || product.version="8.2.2" || product.version="8.2.3" || product.version="8.2.4" || product.version="8.2.5" || product.version="8.2.6" || product.version="8.2.7" || product.version="8.2.8" || product.version="8.2.9" || product.version="8.2.10" || product.version="8.2.11" || product.version="8.2.12" || product.version="8.2.13" || product.version="8.2.14" || product.version="8.2.15" || product.version="8.2.16" || product.version="8.2.17" || product.version="8.2.18" || product.version="8.2.19" || product.version="8.2.20" || product.version="8.2.21" || product.version="8.2.22" || product.version="8.2.23" || product.version="8.2.24" || product.version="8.2.25" || product.version="8.2.26" || product.version="8.2.27" || product.version="8.2.28" || product.version="8.2.29" || product.version="8.2.30" || product.version="8.2.31" || product.version="8.2.32" || product.version="8.2.33" || product.version="8.2.34" || product.version="8.3.0" || product.version="8.3.1" || product.version="8.3.2" || product.version="8.3.3" || product.version="8.3.4" || product.version="8.3.5" || product.version="8.3.6" || product.version="8.3.7" || product.version="8.3.8" || product.version="8.3.9" || product.version="8.3.10" || product.version="8.3.11" || product.version="8.3.12" || product.version="8.3.13" || product.version="8.3.14" || product.version="8.3.15" || product.version="8.3.16" || product.version="8.3.17" || product.version="8.3.18" || product.version="8.3.19" || product.version="8.3.20" || product.version="8.3.21" || product.version="8.3.22" || product.version="8.3.23" || product.version="8.3.24" || product.version="8.3.25" || product.version="8.3.26" || product.version="8.3.27" || product.version="8.3.28" || product.version="8.3.29" || product.version="8.3.30" || product.version="8.3.31" || product.version="8.3.32" || product.version="8.3.33" || product.version="8.3.34" || product.version="8.3.35" || product.version="8.4.0" || product.version="8.4.1" || product.version="8.4.2" || product.version="8.4.3" || product.version="8.4.4" || product.version="8.4.5" || product.version="8.4.6" || product.version="8.4.7" || product.version="8.4.8" || product.version="8.4.9" || product.version="8.4.10" || product.version="8.4.11" || product.version="8.4.12" || product.version="8.4.13" || product.version="8.4.14" || product.version="8.4.15" || product.version="8.4.16" || product.version="8.4.17" || product.version="8.4.18" || product.version="8.4.19" || product.version="8.4.20" || product.version="8.4.21" || product.version="8.4.22" || product.version="8.4.23" || product.version="8.4.24" || product.version="8.4.25" || product.version="8.4.26" || product.version="8.5.0" || product.version="8.5.1" || product.version="8.5.2" || product.version="8.5.3" || product.version="8.5.4" || product.version="8.5.5" || product.version="8.5.6" || product.version="8.5.7" || product.version="8.5.8" || product.version="8.5.9" || product.version="8.5.10" || product.version="8.5.11")
```

> **PHP2Shell 等级说明 / Tier note:** 精确查询依赖 `product.version`（`min_tier="business"`，商业版及以上）。较低会员等级或等级未知时，FofaMap 使用以下通用暴露面回退查询，结果**不含版本过滤**，需进一步核对版本：
```text
(header="PHP/" || header="X-Powered-By: PHP" || app="php")
```


**NemesIIS** — CVE-2026-142748

```text
app="IIS" && app="Microsoft-ASP-NET"
```

**Xinference 远程代码执行** — CVE-2026-61539

```text
app="未来速度-Xinference"
```

**LiteLLM 高危漏洞** — CVE-2026-37004, CVE-2026-145676

```text
app="LiteLLM-API"
```

**MongoDB 高危漏洞** — CVE-2026-118383

```text
app="MongoDB"
```

## 分类概览 / Categories

| 分类 / Category | 产品规则 / Rules | 已确认 / Verified | 示例 / Examples |
|---|---:|---:|---|
| ADSL | 10 | 10 | TP_LINK-TD-8616, TP_LINK-TD-8840TB, TP_LINK-TD-W8901N |
| CDN | 13 | 13 | 酷狗-CDN, L7Cache, PokeCDN |
| CMS | 25 | 10 | WordPress, Discuz, Drupal |
| CMS插件 | 10 | 10 | podPress, Pressflow, qTranslate |
| CRM | 10 | 10 | oroCRM, EMS-CRM-Login, GOT-CRM-Login |
| DNS服务器 | 12 | 12 | TinyDNS, 360-安全DNS, wddns智能DNS管理系统 |
| DVR | 10 | 10 | DBR-M190, DBR-T350, DBR-T450 |
| ERP | 10 | 10 | APERP, 万物工业-ERP, 博库-医院在线考试系统 |
| FTP服务器 | 10 | 10 | Cesar, AXIS-ftp, WinFtp服务器 |
| HR系统 | 10 | 10 | UX绩效系统, HRIS招聘系统, 汇视星查寝考勤系统 |
| IDS | 10 | 10 | 网御-APT, HUAWEI-NIP2050, HUAWEI-NIP5000I |
| KVM切换器 | 10 | 10 | KVM-SV1042, KVM-SV1204, KVM-SV1242 |
| Modem | 10 | 10 | ZTE-ZXV10-H118N, Cybertec-Series-1000, Cybertec-Series-2000 |
| NAS | 14 | 10 | 群晖, QNAP, TrueNAS |
| OA系统 | 36 | 13 | 致远OA, 泛微OA, 泛微E-Office |
| PBX | 4 | 4 | FUSHIONPBX, OpenVox-PBX, Asterisk-PBX |
| SSL证书 | 10 | 10 | RapidSSL-Cert, Apple-IST-CA-2-G1, WoTrus-OV-Server-CA |
| SaaS平台 | 11 | 11 | 惠动科技-裂变宝, Atlantis, 亿美软通-B/S满意通 |
| UPS | 12 | 12 | DELL-UPS, EATON-5P-650, EATON-5P-750 |
| UPS监控 | 10 | 10 | UMG51, UMG60, UMG604 |
| UTM | 10 | 10 | Winconnection, Hansol-NexG-VForce406, Hansol-NexG-VForce1406 |
| VOIP | 10 | 10 | Mitel-6731i, Mitel-6735i, Mitel-6737i |
| VPN | 13 | 13 | 奇安信VPN, FortiSSLVPN, OpenVPN |
| WAF | 12 | 12 | 蓝盾-WAF, 360-一启快, Teros-WAF |
| Web-Service | 11 | 11 | paas-web, 腾讯-Web-Server, eSolar-Cubo-Light |
| Web中间件 | 29 | 10 | Nginx, Apache, Apache Tomcat |
| Web服务器 | 10 | 10 | JEUS, Intrasrv, AMR-WinControl |
| docker管理 | 8 | 8 | Harbor, Portainer, mi-Naftis |
| 上网行为管理系统 | 12 | 12 | SANGFOR上网行为管理, SANGFOR-上网优化管理, SANGFOR-行为感知系统 |
| 专用设备 | 9 | 9 | BackupPC, ABB-SREA-01, V_SOL-V1600G2B |
| 业务解决方案 | 10 | 10 | Skylable-SX, 3DPrinterOS, 碧海威L7云流控运营商版 |
| 串口服务器 | 10 | 10 | GW212, GW312, MOXA/UC7101 |
| 云主机 | 12 | 12 | 初始化京东云面板, 云主机管理控制台, 主机宝Linux版 |
| 云计算 | 12 | 12 | 华铄云服务器, PL云服务系统, 尽职调查云服务 |
| 交换机 | 10 | 10 | H3C-S系列产品, ZYXEL-ES-2024, ZYXEL-ES-2048 |
| 交通行业 | 10 | 10 | 车次查询系统, 微信公交查询系统, 船舶网上申报系统 |
| 人工智能 | 10 | 10 | Chatbox, CVAT-AI, Kotaemon |
| 代理 | 12 | 12 | HAProxy, Traefik, Aptproxy |
| 代理服务器 | 10 | 10 | TMG165, GUI-PROXY, Proxomitron |
| 企业云平台 | 21 | 12 | 用友NC Cloud, Superset, Kubernetes |
| 企业管理 | 10 | 10 | 管理易, CEMIS, 思迅-星食客 |
| 传真 | 5 | 5 | UFax2-产品, Myfax-公司产品, 汉元-万发传真服务器 |
| 公安行业 | 13 | 13 | 志愿警察查询系统, 警务综合管理系统, 执行案件信息查询系统 |
| 关键信息基础设施 | 10 | 10 | 保险, 机场, 核电 |
| 其他企业应用 | 13 | 13 | zkui, Wekan-开源看板, CashFactory |
| 其他安全产品 | 10 | 10 | 海泰-key验证, 金格-key验证, BASIC-AUTH |
| 其他服务器产品 | 11 | 11 | HP-T310, AXIS-70U, TBDev-YSE |
| 其他类型 | 14 | 14 | 深信服NGAF, Nextcloud, Grafana |
| 其他组件 | 12 | 12 | Kafka UI, Nginx Proxy Manager, DORG |
| 其他终端 | 10 | 10 | SM-G900F, SM-G955F, OnePlus3 |
| 其他网络产品 | 28 | 10 | 深信服VPN, 深信服AD, Fortinet |
| 分享模块 | 8 | 8 | ujian, Clicky, jiathis |
| 前端库 | 13 | 13 | Bootstrap, fibjs/0.10.0, fibjs/0.11.0 |
| 加密产品 | 6 | 6 | 信大捷安—密钥管理系统, 密钥管理系统, 加密管理平台 |
| 区块链 | 13 | 13 | cgminer, 挖金后台管理系统, 区块链管理系统后台 |
| 医疗行业 | 10 | 10 | 中药煎药系统, HIS综合查询系统, 体检预约/查询系统 |
| 协作产品 | 26 | 12 | Microsoft Exchange, Zimbra, Roundcube |
| 即插即用设备 | 13 | 13 | RaspberryPi#1, RaspberryPi2-Engine, raspberrypi-AstroBox |
| 台式机 | 12 | 12 | ASUS-PC, Apple-iMac10,1, Apple-iMac11,1 |
| 后门 | 4 | 4 | VB后门, ASP大马, JSP大马 |
| 堡垒机 | 13 | 13 | JumpServer, 云堡垒机, 丞风堡垒机 |
| 大数据 | 17 | 15 | Solr, ZooKeeper, HBase |
| 威胁情报 | 13 | 13 | 威胁情报类产品, 威胁情报监控系统, 企业安全威胁感知系统 |
| 媒体设备 | 10 | 10 | TVW3800, DCX-3450, DCX-3520 |
| 存储管理 | 10 | 10 | Apple-Xserve-RAID, NetApp-NetApp-Release-7.3.4, NetApp-NetApp-Release-7.2.2 |
| 存储系统 | 11 | 11 | Apache Druid, IPSCAN设备, STORAGE-0000 |
| 安全基线 | 1 | 1 | 中电福富-安全基线管理 |
| 安全审计 | 13 | 13 | 网络安全审计系统, 网络行为审计系统, 网御网络审计系统 |
| 安全文件传输 | 10 | 10 | phpATM, 镭速-文件传输系统, CData-RSSBus |
| 安全检测平台 | 10 | 10 | 金电网安网站安全监测系统, 南网数字-蜜罐远程布防系统, LogRhythm-公司产品 |
| 安全网关 | 10 | 10 | JUNIPer-SSG-350M, DELL-SonicWALL-SMA-400, DELL-SonicWALL-SMA-500v |
| 安全软件 | 10 | 10 | Cryptlib, globaleaks, ESET-NOD32 |
| 官网 | 1 | 1 | Facebook-Error |
| 客服系统 | 13 | 13 | PHP121, 68客服系统, 花花网客服系统 |
| 嵌入式Web服务器 | 13 | 13 | IQ3, NET-ARM-Web-Server, Wireless-Product-Web-Server |
| 嵌入式服务器 | 10 | 10 | 即插即用设备, newweb, TCS-QD2040 |
| 工业互联网行业 | 10 | 10 | 优制云, 工业主动防御系统, 工业图纸比对系统 |
| 工业控制 | 10 | 10 | VTScada, PowerLink, RTS-SCADA |
| 工业路由器 | 10 | 10 | USR-DR801, TOPTEL-RG2000-M, TOPTEL-RG2000-V8 |
| 帮助系统 | 10 | 10 | Censura, HelpDocs, Yearning |
| 干扰类数据 | 2 | 2 | 干扰资产, 借贷-规则 |
| 广告联盟 | 10 | 10 | adriver, RevSense, seeyoo广告机 |
| 应用交付 | 3 | 3 | ivanti-VTM, BROADCOM-VTM, FORTINET-FortiGSLB |
| 应用服务器 | 11 | 11 | JBoss, FHFS, Sling |
| 应用网关 | 10 | 10 | Apache APISIX, Spring-GW, 指掌易-零信任·SDP安全网关 |
| 开发框架 | 40 | 21 | ThinkPHP, Laravel, Django |
| 开发模板 | 10 | 10 | PSI, AChat, Namazu |
| 户外广告 | 12 | 12 | 数字标牌管理系统, DSS-数字标牌系统, IPUB联网数字标牌平台 |
| 房地产行业 | 10 | 10 | 聚城物业管理软件, 银亿物业综合管理系统, 住房保障综合管理系统 |
| 打印或复印机 | 10 | 10 | Canon-MF220, Canon-LBP6300, Lenovo-LJ2655 |
| 打印服务器 | 10 | 10 | D_Link-DP-100, D_Link-DP-301, D_Link-DP-302 |
| 托管平台 | 13 | 13 | plesk-Onyx-17.5.3, plesk-Onyx-17.8.1, plesk-Onyx-17.8.2 |
| 扫描仪 | 9 | 9 | Canon-TS8330, Canon-TS5000-series, Canon-TS6000-series |
| 投影仪 | 9 | 9 | XGIMI-H1S, BenQ-W3000, BenQ-W1070 |
| 抗DDOS | 10 | 10 | AW-DDOS, AntiDDoS, FortiDDoS |
| 持续集成和交付 | 2 | 2 | Goploy, Airbyte-Integration-Platform |
| 指纹识别 | 4 | 4 | CS_TimeClock, Dr.ID-門禁考勤系統, ZK-Web-Server |
| 操作系统 | 10 | 10 | NS-BSD, Linux-CERN, Red-Giant-公司产品 |
| 政府行业 | 13 | 13 | 中国商品追溯防伪查询系统, 公共资源综合网上交易系统, 浙江省律师综合管理信息系统 |
| 教学考试系统 | 13 | 13 | ipeer, Judge0, TCExam |
| 教育行业 | 10 | 10 | ACAA考试系统登录, 乐智教育系统beta, ROMI在线培训系统 |
| 数字出版 | 10 | 10 | 优阅数字图书馆, posterous, OpenNemas |
| 数据库 | 30 | 18 | Redis, MySQL, PostgreSQL |
| 数据库审计 | 10 | 10 | 数据库审计系统, 建行云数据库审计系统, 数据库审计系统UDB |
| 数据库管理工具 | 10 | 10 | SQLiteManager, MySQL-Control-Panel, FileMakerPro/4.0 |
| 数据防丢失 | 11 | 11 | LD5200, LD2100, 天融信数据防泄漏系统 |
| 文件管理 | 13 | 13 | GoAnywhere-6.2.4, GoAnywhere-5.0.1, GoAnywhere-5.3.2 |
| 文档管理 | 13 | 13 | 国舜文档管理系统, FS-文件管理系统, WBH-档案管理系统 |
| 日志分析 | 10 | 10 | ModLogAn, 锐捷-大数据安全平台, 建恒信安-日志审计系统 |
| 日志分析系统 | 13 | 13 | FortiAnalyzer-VM, Fortianalyzer-800B, FortiAnalyzer-200D |
| 智能家居 | 10 | 10 | EATON-SC200, TOSHIBA-REGZA-19B3, TOSHIBA-REGZA-26B3 |
| 服务器模块 | 10 | 10 | CISCO-VCI, brother-NC-01h, brother-NC-02w |
| 服务器管理 | 43 | 11 | Swagger, Gitea, Gogs |
| 机房监控 | 12 | 12 | iMonitor-DND, AVTECH-TemPageR-3E, AVTECH-TemPageR-4E |
| 水解决方案 | 3 | 3 | 东方世纪-东方祥云, HEDA-智慧水务, InfoMaster-产品 |
| 流量管理 | 13 | 13 | D_Link-DPF-500, InfiniStream-CDM, cPanel-TraceWatch |
| 消息队列 | 13 | 13 | Kafka, RabbitMQ, ActiveMQ |
| 源代码管理 | 12 | 12 | GitLab, SegPub, WebGUI |
| 漏洞扫描 | 12 | 12 | WSTOOL, 铱迅漏洞扫描系统, 天镜脆弱性扫描与管理系统 |
| 物理隔离 | 6 | 6 | 网神-数据自动导入系统, 联软科技-UniNXG, H3C-安全隔离与信息交换系统 |
| 物联网行业 | 10 | 10 | Aliot, armv4l平台, armv5l平台 |
| 电信、邮政行业 | 12 | 12 | BOSS系统登录, 七宝MDR电话录音查询系统, ARRIS-DOCSIS-CMTS |
| 电力行业 | 10 | 10 | 临岐供电所记录系统, 思源充电桩运营平台, 奥动电巴ASS系统 |
| 电商系统 | 10 | 10 | Axous, ECMall, buscape |
| 监控系统 | 13 | 13 | Airflow, Apache SkyWalking, Apache Ranger |
| 石油行业 | 4 | 4 | 加油卡系统, 加油站管理系统, 中石化加油卡查询系统 |
| 硬件服务器 | 10 | 10 | Atop-SE5001A, Atop-SE5001-S2, Atop-SE5001-S5N |
| 移动或商业热点 | 10 | 10 | D_Link-DWL-810+, D_Link-DWL-700AP, D_Link-DWL-2000AP |
| 站长平台 | 10 | 10 | 神马-站长平台, 360-站长平台, Baidu-站长平台 |
| 笔记本 | 12 | 12 | NEC-LAVIE, NEC-NOTEPC, FUJITSU-A573 |
| 终端安全 | 12 | 12 | 默安主机安全防护系统, V8+终端安全系统Web控制台, 护卫神·主机大师-V3.0.0 |
| 统计分析 | 11 | 11 | 易分析, 51la, Mint |
| 网关 | 10 | 10 | BGP协议, H3C-MG6050多媒体网关, ADTRAN-Total-Access-904 |
| 网站云防护 | 10 | 10 | SUCURi, 360wzws, 安恒信息-云防护 |
| 网站模块 | 10 | 10 | mod_jk, mod_hive, mod_apreq2 |
| 网络模块 | 10 | 10 | CISCO-4600, ZTE-Access, MOXA-E1210 |
| 网络空间测绘 | 10 | 10 | D01-探针, 观星-观星台, 奇安信-全球鹰 |
| 网络设备操作系统 | 10 | 10 | DELL-EMC_DATA_DOMAIN, DELL-Isilon-OneFS-DNALink, DELL-Isilon-OneFS-kcisilon |
| 网闸 | 10 | 10 | 网神-光闸, 安全隔离与交换信息系统, 辰锐信息-单向传输系统 |
| 脚本语言 | 11 | 11 | Ruby, Lua/5.1, Lua/5.1.4 |
| 自动化控制 | 10 | 10 | Campbell_SCIENTIFIC-RCS-CR3000-WNM, Campbell_SCIENTIFIC-RCS-CR3000-WEP, Campbell_SCIENTIFIC-RCS-CR3000-VOU |
| 虚拟化 | 10 | 10 | xen4, 易方-EfangVHost, Docker-Enterprise |
| 视频会议 | 10 | 10 | AVAYA-XTE240, Sony-PCS-1-Web-Control, Sony-PCS-11-Web-Control |
| 视频监控 | 15 | 10 | 海康威视, 天地伟业, Axis |
| 视频管理产品 | 10 | 10 | HIKVISION-iVMS-5000-安防集成平台, HIKVISION-iVMS-7200-安防集成平台, HIKVISION-iVMS-8310-安防集成平台 |
| 论坛社区 | 13 | 13 | OvBB, TypePad, WiFiDog |
| 访问控制系统 | 13 | 13 | SONY数字身份管理系统, OTPPlus认证管理系统, SKFRM-人脸识别管理系统 |
| 负载均衡 | 11 | 11 | F5 BIG-IP, Citrix ADC, PIOLINK负载均衡 |
| 财务系统 | 13 | 13 | 用友NC, 用友U8, xpe |
| 路由器 | 10 | 10 | SMC-router, H3C-AM8000, LINKSYS-WAP |
| 身份认证系统 | 13 | 13 | 统一认证系统, 连网认证系统, 芸台购统一认证系统 |
| 软件工具 | 12 | 12 | Jenkins, Redis Commander, WANem |
| 运维系统 | 10 | 10 | 3k运维系统, 运维支撑工作台, CORS运维系统 |
| 远程管理 | 16 | 11 | 向日葵, ToDesk, RustDesk |
| 邮件安全 | 10 | 10 | 魔盾邮件安全, KILL邮件安全网关, 网御邮件安全管理系统 |
| 邮件服务器 | 10 | 10 | ESMTP, CloudMail, E-MailRelay |
| 邮件系统 | 10 | 10 | MailMe, Top-Mail, corpmail |
| 金融行业 | 13 | 13 | 资产证券化查询系统, 保险高管在线培训系统, 承保理赔信息查询系统 |
| 门禁系统 | 10 | 10 | 門禁差勤管理系統, 七友-CYT-200SC, 创思软件-门禁视频管理系统 |
| 问题单管理 | 10 | 10 | mantis, AI问题管理系统, BUG提交管理系统 |
| 防火墙 | 11 | 11 | Cisco ASA, FORTINET-FG-80c, FORTINET-FG-60D |
| 防病毒 | 10 | 10 | 奇安信天擎, 360私有云杀毒管理系统, 网御星云-防病毒网关系统 |
| 防篡改系统 | 9 | 9 | 网页防篡改系统, 天翼云-网页防篡改系统, 天融信-网页防篡改系统 |
| 零信任 | 9 | 9 | NSFOCUS-零信任, SANGFOR-aTrust, 奇安信-网神零信任身份服务系统 |
| 项目管理 | 11 | 11 | Confluence, 5D-BIM-工程项目总控系统, e万行动-农村孤儿助养项目信息系统 |
| 黑客工具 | 13 | 13 | frp, Mars, Lanproxy |
| IPS（旧分类兼容 / legacy category） | 3 | 3 | 入侵防御系统, 天清入侵防御系统, 捷普入侵防御系统 |

## 全部产品规则 / Product reference (1909)

| 名称 / Name | 分类 / Category | 查询 / Query | 状态 / Status | 确认日期 / Checked |
|---|---|---|---|---|
| ThinkPHP | 开发框架 | `app="ThinkPHP"` | verified | 2026-11-02 |
| Laravel | 开发框架 | `app="Laravel"` | legacy |  |
| Django | 开发框架 | `app="django"` | verified | 2026-11-02 |
| Flask | 开发框架 | `app="Flask"` | legacy |  |
| FastAPI | 开发框架 | `app="FastAPI"` | legacy |  |
| Spring | 开发框架 | `app="vmware-Spring-Framework"` | verified | 2026-11-02 |
| Struts2 | 开发框架 | `app="Struts2"` | verified | 2026-11-02 |
| ASP.NET | 开发框架 | `app="ASP.NET"` | legacy |  |
| Node.js | 开发框架 | `app="Node.js"` | legacy |  |
| Express | 开发框架 | `app="Express"` | verified | 2026-11-02 |
| Yii | 开发框架 | `app="Yii"` | legacy |  |
| CodeIgniter | 开发框架 | `app="CodeIgniter"` | legacy |  |
| Symfony | 开发框架 | `app="Symfony"` | legacy |  |
| Ruby on Rails | 开发框架 | `app="Ruby-on-Rails"` | verified | 2026-11-02 |
| Beego | 开发框架 | `app="Beego"` | legacy |  |
| Gin | 开发框架 | `app="Gin"` | legacy |  |
| Dubbo | 开发框架 | `app="APACHE-dubbo"` | verified | 2026-11-02 |
| Shiro | 开发框架 | `app="APACHE-Shiro"` | verified | 2026-11-02 |
| Fastjson | 开发框架 | `app="Fastjson"` | legacy |  |
| MyBatis | 开发框架 | `app="MyBatis"` | legacy |  |
| Hibernate | 开发框架 | `app="Hibernate"` | legacy |  |
| Vue | 开发框架 | `app="Vue.js"` | legacy |  |
| React | 开发框架 | `app="React"` | legacy |  |
| Bootstrap | 前端库 | `app="Bootstrap"` | verified | 2026-12-26 |
| ThinkCMF | 开发框架 | `app="ThinkCMF"` | legacy |  |
| JeecgBoot | 开发框架 | `app="JeecgBoot"` | legacy |  |
| RuoYi | 开发框架 | `app="RuoYi"` | legacy |  |
| Knife4j | 开发框架 | `app="Knife4j"` | legacy |  |
| Swagger | 服务器管理 | `app="Swagger"` | legacy |  |
| Nginx | Web中间件 | `app="Nginx"` | legacy |  |
| Apache | Web中间件 | `app="APACHE-HTTP_Server"` | legacy |  |
| Apache Tomcat | Web中间件 | `app="Apache Tomcat"` | legacy |  |
| Microsoft-IIS | Web中间件 | `app="Microsoft-IIS"` | legacy |  |
| WebLogic | Web中间件 | `app="BEA-WebLogic-Server"` | legacy |  |
| JBoss | 应用服务器 | `app="JBoss"` | verified | 2026-11-02 |
| Jetty | Web中间件 | `app="Jetty"` | legacy |  |
| OpenResty | Web中间件 | `app="OpenResty"` | legacy |  |
| Tengine | Web中间件 | `app="Tengine"` | legacy |  |
| Caddy | Web中间件 | `app="Caddy"` | legacy |  |
| Lighttpd | Web中间件 | `app="lighttpd"` | legacy |  |
| Resin | Web中间件 | `app="Resin"` | legacy |  |
| GlassFish | Web中间件 | `app="GlassFish"` | legacy |  |
| TongWeb | Web中间件 | `app="TongWeb"` | legacy |  |
| BES | Web中间件 | `app="BES"` | legacy |  |
| WebSphere | Web中间件 | `app="IBM-WebSphere"` | legacy |  |
| Undertow | Web中间件 | `app="Undertow"` | legacy |  |
| HAProxy | 代理 | `app="HAPROXY"` | verified | 2026-11-02 |
| Traefik | 代理 | `app="Traefik"` | verified | 2026-11-02 |
| Squid | Web中间件 | `app="Squid"` | legacy |  |
| Varnish | Web中间件 | `app="Varnish"` | legacy |  |
| IIS-FTP | Web中间件 | `app="Microsoft-FTP"` | legacy |  |
| Redis | 数据库 | `app="redis"` | verified | 2026-11-02 |
| MySQL | 数据库 | `app="MySQL"` | legacy |  |
| PostgreSQL | 数据库 | `app="PostgreSQL"` | verified | 2026-11-02 |
| MongoDB | 数据库 | `app="MongoDB"` | legacy |  |
| Elasticsearch | 数据库 | `app="Elasticsearch"` | verified | 2026-11-02 |
| Microsoft SQL Server | 数据库 | `app="Microsoft-SQL-Server"` | verified | 2026-11-02 |
| Oracle | 数据库 | `app="Oracle"` | legacy |  |
| Kafka | 消息队列 | `app="kafka"` | verified | 2026-11-02 |
| RabbitMQ | 消息队列 | `app="RabbitMQ"` | verified | 2026-12-26 |
| Memcached | 数据库 | `app="Memcached"` | legacy |  |
| ClickHouse | 数据库 | `app="ClickHouse"` | verified | 2026-11-02 |
| CouchDB | 数据库 | `app="APACHE-CouchDB"` | verified | 2026-11-02 |
| InfluxDB | 数据库 | `app="InfluxDB"` | legacy |  |
| Neo4j | 数据库 | `app="Neo4j"` | legacy |  |
| Cassandra | 数据库 | `app="APACHE-Cassandra"` | verified | 2026-11-02 |
| Solr | 大数据 | `app="APACHE-Solr"` | verified | 2026-11-02 |
| ZooKeeper | 大数据 | `app="APACHE-ZooKeeper"` | verified | 2026-11-02 |
| ActiveMQ | 消息队列 | `app="APACHE-ActiveMQ"` | verified | 2026-11-02 |
| RocketMQ | 消息队列 | `app="APACHE-RocketMQ"` | verified | 2026-11-02 |
| HBase | 大数据 | `app="APACHE-HBase"` | verified | 2026-11-02 |
| Hive | 数据库 | `app="Apache-Hive"` | legacy |  |
| TiDB | 数据库 | `app="TiDB"` | legacy |  |
| 达梦 | 数据库 | `app="DM-Database"` | legacy |  |
| 人大金仓 | 数据库 | `app="Kingbase"` | legacy |  |
| OpenSearch | 数据库 | `app="OpenSearch"` | legacy |  |
| Druid监控 | 数据库 | `app="Alibaba-Druid"` | legacy |  |
| Apache Druid | 存储系统 | `app="APACHE-Druid"` | verified | 2026-11-02 |
| 致远OA | OA系统 | `app="致远互联-OA"` | legacy |  |
| 泛微OA | OA系统 | `app="泛微-协同办公OA"` | verified | 2026-11-02 |
| 泛微E-Office | OA系统 | `app="泛微-EOffice"` | verified | 2026-11-02 |
| 用友NC | 财务系统 | `app="用友-UFIDA-NC"` | verified | 2026-12-26 |
| 用友U8 | 财务系统 | `app="用友-U8"` | verified | 2026-12-26 |
| 用友GRP | OA系统 | `app="用友-GRP-U8"` | legacy |  |
| 用友畅捷通 | OA系统 | `app="用友畅捷通"` | legacy |  |
| 金蝶EAS | OA系统 | `app="金蝶"` | legacy |  |
| 金蝶云星空 | OA系统 | `app="金蝶云星空"` | legacy |  |
| 金蝶K3 | OA系统 | `app="金蝶-K3"` | legacy |  |
| 万户OA | OA系统 | `app="万户网络-ezOFFICE"` | verified | 2026-11-02 |
| 华天动力OA | OA系统 | `app="华天动力-OA"` | legacy |  |
| 金和OA | OA系统 | `app="金和网络-金和OA"` | legacy |  |
| 红帆OA | OA系统 | `app="红帆-ioffice"` | legacy |  |
| 新点OA | OA系统 | `app="新点OA"` | legacy |  |
| 协众OA | OA系统 | `app="协众OA"` | legacy |  |
| 信呼OA | OA系统 | `app="信呼OA"` | legacy |  |
| 一米OA | OA系统 | `app="一米OA"` | legacy |  |
| SAP NetWeaver | OA系统 | `app="SAP-NetWeaver"` | legacy |  |
| Odoo | OA系统 | `app="Odoo"` | legacy |  |
| 浪潮GS | OA系统 | `app="浪潮-GS"` | legacy |  |
| 用友NC Cloud | 企业云平台 | `app="用友-NC-Cloud"` | verified | 2026-11-02 |
| 泛微E-cology | OA系统 | `app="泛微-ecology"` | legacy |  |
| 致远A8 | OA系统 | `app="致远互联-A8"` | legacy |  |
| 宏景HR | OA系统 | `app="宏景-HR"` | legacy |  |
| 明源云 | OA系统 | `app="明源云"` | legacy |  |
| 广联达 | OA系统 | `app="广联达"` | legacy |  |
| 帆软报表 | OA系统 | `app="FineReport"` | legacy |  |
| 禅道 | OA系统 | `app="禅道"` | legacy |  |
| 深信服VPN | 其他网络产品 | `app="SANGFOR-SSL-VPN"` | legacy |  |
| 深信服NGAF | 其他类型 | `app="SANGFOR-NGAF"` | verified | 2026-11-02 |
| 深信服AD | 其他网络产品 | `app="SANGFOR-应用交付AD"` | legacy |  |
| 奇安信VPN | VPN | `app="奇安信-VPN"` | verified | 2026-11-02 |
| 奇安信天擎 | 防病毒 | `app="奇安信-天擎"` | verified | 2026-12-26 |
| Fortinet | 其他网络产品 | `app="FORTINET-防火墙"` | legacy |  |
| FortiSSLVPN | VPN | `app="FORTINET-SSLVPN"` | verified | 2026-11-02 |
| Cisco ASA | 防火墙 | `app="CISCO-ASA"` | verified | 2026-11-02 |
| Pulse Secure | 其他网络产品 | `app="PULSE-SECURE-VPN"` | legacy |  |
| Array VPN | 其他网络产品 | `app="Array-VPN"` | legacy |  |
| Ruijie | 其他网络产品 | `app="Ruijie"` | legacy |  |
| 天融信VPN | 其他网络产品 | `app="天融信-VPN"` | legacy |  |
| 启明星辰 | 其他网络产品 | `app="Venustech"` | legacy |  |
| 绿盟WAF | 其他网络产品 | `app="NSFOCUS-WAF"` | legacy |  |
| 安恒明御 | 其他网络产品 | `app="安恒信息-明御WAF"` | legacy |  |
| 长亭WAF | 其他网络产品 | `app="长亭科技-WAF"` | legacy |  |
| 雷池WAF | 其他网络产品 | `app="SafeLine"` | legacy |  |
| Palo Alto | 其他网络产品 | `app="PaloAlto-防火墙"` | legacy |  |
| Check Point | 其他网络产品 | `app="Check_Point"` | legacy |  |
| SonicWall | 其他网络产品 | `app="SONICWALL-SSL-VPN"` | legacy |  |
| F5 BIG-IP | 负载均衡 | `app="f5-BIGIP"` | verified | 2026-12-26 |
| Citrix ADC | 负载均衡 | `app="citrix-Netscaler"` | verified | 2026-12-26 |
| OpenVPN | VPN | `app="OPENVPN"` | verified | 2026-11-02 |
| 山石网科 | 其他网络产品 | `app="Hillstone"` | legacy |  |
| 360天擎 | 其他网络产品 | `app="360天擎"` | legacy |  |
| Cloudflare | 其他网络产品 | `app="Cloudflare"` | legacy |  |
| Microsoft Exchange | 协作产品 | `app="Microsoft-Exchange"` | legacy |  |
| Zimbra | 协作产品 | `app="Zimbra"` | legacy |  |
| Roundcube | 协作产品 | `app="Roundcube"` | legacy |  |
| Coremail | 协作产品 | `app="Coremail"` | legacy |  |
| 亿邮 | 协作产品 | `app="亿邮"` | legacy |  |
| RainLoop | 协作产品 | `app="RainLoop"` | legacy |  |
| SquirrelMail | 协作产品 | `app="SquirrelMail"` | legacy |  |
| IceWarp | 协作产品 | `app="IceWarp"` | legacy |  |
| Confluence | 项目管理 | `app="ATLASSIAN-Confluence"` | verified | 2026-11-02 |
| Jira | 协作产品 | `app="JIRA"` | legacy |  |
| ShowDoc | 协作产品 | `app="ShowDoc"` | legacy |  |
| YApi | 协作产品 | `app="YApi"` | legacy |  |
| Nextcloud | 其他类型 | `app="Nextcloud"` | verified | 2026-11-02 |
| ownCloud | 协作产品 | `app="ownCloud"` | legacy |  |
| Seafile | 协作产品 | `app="Seafile"` | legacy |  |
| 可道云 | 协作产品 | `app="KodExplorer"` | legacy |  |
| Grafana | 其他类型 | `app="Grafana"` | verified | 2026-11-02 |
| Jenkins | 软件工具 | `app="Jenkins"` | verified | 2026-11-02 |
| GitLab | 源代码管理 | `app="GitLab"` | verified | 2026-12-26 |
| Gitea | 服务器管理 | `app="Gitea"` | legacy |  |
| Gogs | 服务器管理 | `app="Gogs"` | legacy |  |
| Harbor | docker管理 | `app="HARBOR"` | verified | 2026-12-26 |
| Nexus | 服务器管理 | `app="Nexus"` | legacy |  |
| Artifactory | 服务器管理 | `app="Artifactory"` | legacy |  |
| Kibana | 服务器管理 | `app="Kibana"` | legacy |  |
| phpMyAdmin | 服务器管理 | `app="phpMyAdmin"` | legacy |  |
| Adminer | 服务器管理 | `app="Adminer"` | legacy |  |
| pgAdmin | 服务器管理 | `app="pgAdmin"` | legacy |  |
| Nacos | 服务器管理 | `app="Nacos"` | legacy |  |
| xxl-job | 服务器管理 | `app="xxl-job"` | legacy |  |
| Apollo | 服务器管理 | `app="Apollo"` | legacy |  |
| Consul | 服务器管理 | `app="Consul"` | legacy |  |
| Vault | 服务器管理 | `app="Vault"` | legacy |  |
| Zabbix | 服务器管理 | `app="ZABBIX-监控系统"` | legacy |  |
| Prometheus | 服务器管理 | `app="Prometheus"` | legacy |  |
| Webmin | 服务器管理 | `app="Webmin"` | legacy |  |
| 宝塔 | 服务器管理 | `app="宝塔-BT.cn"` | legacy |  |
| 1Panel | 服务器管理 | `app="1Panel"` | legacy |  |
| cPanel | 服务器管理 | `app="cPanel"` | legacy |  |
| Plesk | 服务器管理 | `app="Plesk"` | legacy |  |
| JumpServer | 堡垒机 | `app="Jumpserver"` | verified | 2026-11-02 |
| Rancher | 服务器管理 | `app="Rancher"` | legacy |  |
| Portainer | docker管理 | `app="portainer"` | verified | 2026-12-26 |
| SonarQube | 服务器管理 | `app="SonarQube"` | legacy |  |
| Airflow | 监控系统 | `app="APACHE-Airflow"` | verified | 2026-11-02 |
| Superset | 企业云平台 | `app="APACHE-Superset"` | verified | 2026-11-02 |
| Jupyter | 服务器管理 | `app="Jupyter-Notebook"` | legacy |  |
| DolphinScheduler | 服务器管理 | `app="DolphinScheduler"` | legacy |  |
| Cacti | 服务器管理 | `app="Cacti"` | legacy |  |
| Nagios | 服务器管理 | `app="Nagios"` | legacy |  |
| Netdata | 服务器管理 | `app="Netdata"` | legacy |  |
| Uptime Kuma | 服务器管理 | `app="Uptime-Kuma"` | legacy |  |
| Kubernetes Dashboard | 服务器管理 | `app="Kubernetes-Dashboard"` | legacy |  |
| phpStudy | 服务器管理 | `app="phpStudy"` | legacy |  |
| WDCP | 服务器管理 | `app="WDCP"` | legacy |  |
| Kubernetes | 企业云平台 | `app="Kubernetes"` | legacy |  |
| Docker | 企业云平台 | `app="Docker-Daemon"` | legacy |  |
| MinIO | 企业云平台 | `app="MinIO"` | legacy |  |
| etcd | 企业云平台 | `app="etcd"` | legacy |  |
| VMware ESXi | 企业云平台 | `app="VMware-ESXi"` | legacy |  |
| vCenter | 企业云平台 | `app="VMware-vCenter"` | legacy |  |
| Proxmox | 企业云平台 | `app="Proxmox-VE"` | legacy |  |
| OpenStack | 企业云平台 | `app="OpenStack"` | legacy |  |
| Istio | 企业云平台 | `app="Istio"` | legacy |  |
| 海康威视 | 视频监控 | `app="HIKVISION-视频监控"` | legacy |  |
| 天地伟业 | 视频监控 | `app="Tiandy"` | legacy |  |
| Axis | 视频监控 | `app="AXIS"` | legacy |  |
| Foscam | 视频监控 | `app="Foscam"` | legacy |  |
| 中威电子 | 视频监控 | `app="TVT"` | legacy |  |
| WordPress | CMS | `app="WordPress"` | legacy |  |
| Discuz | CMS | `app="Discuz"` | legacy |  |
| Drupal | CMS | `app="Drupal"` | legacy |  |
| Joomla | CMS | `app="Joomla"` | legacy |  |
| DedeCMS | CMS | `app="DedeCMS"` | legacy |  |
| EmpireCMS | CMS | `app="EmpireCMS"` | legacy |  |
| PHPCMS | CMS | `app="PHPCMS"` | legacy |  |
| MetInfo | CMS | `app="MetInfo"` | legacy |  |
| Typecho | CMS | `app="Typecho"` | legacy |  |
| Ghost | CMS | `app="Ghost"` | legacy |  |
| PbootCMS | CMS | `app="PbootCMS"` | legacy |  |
| ECShop | CMS | `app="ECShop"` | legacy |  |
| Magento | CMS | `app="Magento"` | legacy |  |
| ShopXO | CMS | `app="ShopXO"` | legacy |  |
| 群晖 | NAS | `app="Synology"` | legacy |  |
| QNAP | NAS | `app="QNAP-NAS"` | legacy |  |
| TrueNAS | NAS | `app="TrueNAS"` | legacy |  |
| OpenMediaVault | NAS | `app="OpenMediaVault"` | legacy |  |
| 向日葵 | 远程管理 | `app="Oray"` | legacy |  |
| ToDesk | 远程管理 | `app="ToDesk"` | legacy |  |
| RustDesk | 远程管理 | `app="RustDesk"` | legacy |  |
| TeamViewer | 远程管理 | `app="TeamViewer"` | legacy |  |
| AnyDesk | 远程管理 | `app="AnyDesk"` | legacy |  |
| Guacamole | 远程管理 | `app="guacamole"` | verified | 2026-12-26 |
| Hadoop | 大数据 | `app="Hadoop"` | verified | 2026-12-26 |
| Spark | 大数据 | `app="Apache-Spark"` | legacy |  |
| Flink | 大数据 | `app="APACHE-Flink"` | verified | 2026-11-02 |
| Hue | 大数据 | `app="Hue"` | legacy |  |
| Ambari | 大数据 | `app="APACHE-Ambari"` | verified | 2026-11-02 |
| UEditor | CMS | `app="UEditor"` | legacy |  |
| Spring Boot | 开发框架 | `app="vmware-SpringBoot-Framework"` | verified | 2026-11-02 |
| Spring Boot Admin | 开发框架 | `app="Spring-Boot-Admin"` | verified | 2026-11-02 |
| Apache APISIX | 应用网关 | `app="APACHE-APISIX"` | verified | 2026-12-26 |
| Kafka UI | 其他组件 | `app="APACHE-Kafka-UI"` | verified | 2026-11-02 |
| Apache Doris | 数据库 | `app="APACHE-DORIS"` | verified | 2026-11-02 |
| Nginx Proxy Manager | 其他组件 | `app="Nginx-Proxy-Manager"` | verified | 2026-11-02 |
| nginxWebUI | 服务器管理 | `app="nginxWebUI"` | verified | 2026-11-02 |
| Redis Commander | 软件工具 | `app="Redis-Commander"` | verified | 2026-11-02 |
| RedisInsight | 其他类型 | `app="RedisInsight"` | verified | 2026-11-02 |
| Spring Security | 开发框架 | `app="vmware-Spring-Security"` | verified | 2026-11-02 |
| Apache Guacamole | 远程管理 | `app="APACHE-Guacamole"` | verified | 2026-11-02 |
| Apache SkyWalking | 监控系统 | `app="APACHE-Skywalking"` | verified | 2026-11-02 |
| Apache Ranger | 监控系统 | `app="Apache-Ranger"` | verified | 2026-11-02 |
| Ruby | 脚本语言 | `app="Ruby"` | verified | 2026-11-02 |
| JEUS | Web服务器 | `app="JEUS"` | verified | 2026-12-26 |
| Intrasrv | Web服务器 | `app="Intrasrv"` | verified | 2026-12-26 |
| AMR-WinControl | Web服务器 | `app="AMR-WinControl"` | verified | 2026-12-26 |
| MailMe | 邮件系统 | `app="MailMe"` | verified | 2026-12-26 |
| Top-Mail | 邮件系统 | `app="Top-Mail"` | verified | 2026-12-26 |
| corpmail | 邮件系统 | `app="corpmail"` | verified | 2026-12-26 |
| Canon-MF220 | 打印或复印机 | `app="Canon-MF220"` | verified | 2026-12-26 |
| Canon-LBP6300 | 打印或复印机 | `app="Canon-LBP6300"` | verified | 2026-12-26 |
| Lenovo-LJ2655 | 打印或复印机 | `app="Lenovo-LJ2655"` | verified | 2026-12-26 |
| SMC-router | 路由器 | `app="SMC-router"` | verified | 2026-12-26 |
| H3C-AM8000 | 路由器 | `app="H3C-AM8000"` | verified | 2026-12-26 |
| LINKSYS-WAP | 路由器 | `app="LINKSYS-WAP"` | verified | 2026-12-26 |
| DORG | 其他组件 | `app="DORG"` | verified | 2026-12-26 |
| D_Link-DCS-2000 | 视频监控 | `app="D_Link-DCS-2000"` | verified | 2026-12-26 |
| D_Link-DCS-2100 | 视频监控 | `app="D_Link-DCS-2100"` | verified | 2026-12-26 |
| D_Link-DCS-2210 | 视频监控 | `app="D_Link-DCS-2210"` | verified | 2026-12-26 |
| NS-BSD | 操作系统 | `app="NS-BSD"` | verified | 2026-12-26 |
| Linux-CERN | 操作系统 | `app="Linux-CERN"` | verified | 2026-12-26 |
| Red-Giant-公司产品 | 操作系统 | `app="Red-Giant-公司产品"` | verified | 2026-12-26 |
| EZCMS | CMS | `app="EZCMS"` | verified | 2026-12-26 |
| HoloCMS | CMS | `app="HoloCMS"` | verified | 2026-12-26 |
| Gallery | CMS | `app="Gallery"` | verified | 2026-12-26 |
| H3C-S系列产品 | 交换机 | `app="H3C-S系列产品"` | verified | 2026-12-26 |
| ZYXEL-ES-2024 | 交换机 | `app="ZYXEL-ES-2024"` | verified | 2026-12-26 |
| ZYXEL-ES-2048 | 交换机 | `app="ZYXEL-ES-2048"` | verified | 2026-12-26 |
| TP_LINK-TD-8616 | ADSL | `app="TP_LINK-TD-8616"` | verified | 2026-12-26 |
| TP_LINK-TD-8840TB | ADSL | `app="TP_LINK-TD-8840TB"` | verified | 2026-12-26 |
| TP_LINK-TD-W8901N | ADSL | `app="TP_LINK-TD-W8901N"` | verified | 2026-12-26 |
| DELL-EMC_DATA_DOMAIN | 网络设备操作系统 | `app="DELL-EMC_DATA_DOMAIN"` | verified | 2026-12-26 |
| DELL-Isilon-OneFS-DNALink | 网络设备操作系统 | `app="DELL-Isilon-OneFS-DNALink"` | verified | 2026-12-26 |
| DELL-Isilon-OneFS-kcisilon | 网络设备操作系统 | `app="DELL-Isilon-OneFS-kcisilon"` | verified | 2026-12-26 |
| BGP协议 | 网关 | `app="BGP协议"` | verified | 2026-12-26 |
| H3C-MG6050多媒体网关 | 网关 | `app="H3C-MG6050多媒体网关"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-904 | 网关 | `app="ADTRAN-Total-Access-904"` | verified | 2026-12-26 |
| Lantronix-UDS | 远程管理 | `app="Lantronix-UDS"` | verified | 2026-12-26 |
| 管理易 | 企业管理 | `app="管理易"` | verified | 2026-12-26 |
| CEMIS | 企业管理 | `app="CEMIS"` | verified | 2026-12-26 |
| 思迅-星食客 | 企业管理 | `app="思迅-星食客"` | verified | 2026-12-26 |
| WANem | 软件工具 | `app="WANem"` | verified | 2026-12-26 |
| EATON-SC200 | 智能家居 | `app="EATON-SC200"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-19B3 | 智能家居 | `app="TOSHIBA-REGZA-19B3"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-26B3 | 智能家居 | `app="TOSHIBA-REGZA-26B3"` | verified | 2026-12-26 |
| VTScada | 工业控制 | `app="VTScada"` | verified | 2026-12-26 |
| PowerLink | 工业控制 | `app="PowerLink"` | verified | 2026-12-26 |
| RTS-SCADA | 工业控制 | `app="RTS-SCADA"` | verified | 2026-12-26 |
| Mitel-6731i | VOIP | `app="Mitel-6731i"` | verified | 2026-12-26 |
| Mitel-6735i | VOIP | `app="Mitel-6735i"` | verified | 2026-12-26 |
| Mitel-6737i | VOIP | `app="Mitel-6737i"` | verified | 2026-12-26 |
| FORTINET-FG-80c | 防火墙 | `app="FORTINET-FG-80c"` | verified | 2026-12-26 |
| FORTINET-FG-60D | 防火墙 | `app="FORTINET-FG-60D"` | verified | 2026-12-26 |
| mod_jk | 网站模块 | `app="mod_jk"` | verified | 2026-12-26 |
| mod_hive | 网站模块 | `app="mod_hive"` | verified | 2026-12-26 |
| mod_apreq2 | 网站模块 | `app="mod_apreq2"` | verified | 2026-12-26 |
| CASA-C10G | 其他网络产品 | `app="CASA-C10G"` | verified | 2026-12-26 |
| CASA-C40G | 其他网络产品 | `app="CASA-C40G"` | verified | 2026-12-26 |
| CASA-C100G | 其他网络产品 | `app="CASA-C100G"` | verified | 2026-12-26 |
| D_Link-DWL-810+ | 移动或商业热点 | `app="D_Link-DWL-810+"` | verified | 2026-12-26 |
| D_Link-DWL-700AP | 移动或商业热点 | `app="D_Link-DWL-700AP"` | verified | 2026-12-26 |
| D_Link-DWL-2000AP | 移动或商业热点 | `app="D_Link-DWL-2000AP"` | verified | 2026-12-26 |
| Aliot | 物联网行业 | `app="Aliot"` | verified | 2026-12-26 |
| armv4l平台 | 物联网行业 | `app="armv4l平台"` | verified | 2026-12-26 |
| armv5l平台 | 物联网行业 | `app="armv5l平台"` | verified | 2026-12-26 |
| Lua/5.1 | 脚本语言 | `app="Lua/5.1"` | verified | 2026-12-26 |
| Lua/5.1.4 | 脚本语言 | `app="Lua/5.1.4"` | verified | 2026-12-26 |
| Dorado | Web中间件 | `app="Dorado"` | verified | 2026-12-26 |
| Webesp | Web中间件 | `app="Webesp"` | verified | 2026-12-26 |
| HornetQ | Web中间件 | `app="HornetQ"` | verified | 2026-12-26 |
| FHFS | 应用服务器 | `app="FHFS"` | verified | 2026-12-26 |
| Sling | 应用服务器 | `app="Sling"` | verified | 2026-12-26 |
| CISCO-VCI | 服务器模块 | `app="CISCO-VCI"` | verified | 2026-12-26 |
| brother-NC-01h | 服务器模块 | `app="brother-NC-01h"` | verified | 2026-12-26 |
| brother-NC-02w | 服务器模块 | `app="brother-NC-02w"` | verified | 2026-12-26 |
| 海泰-key验证 | 其他安全产品 | `app="海泰-key验证"` | verified | 2026-12-26 |
| 金格-key验证 | 其他安全产品 | `app="金格-key验证"` | verified | 2026-12-26 |
| BASIC-AUTH | 其他安全产品 | `app="BASIC-AUTH"` | verified | 2026-12-26 |
| NaviCOPA | 服务器管理 | `app="NaviCOPA"` | verified | 2026-12-26 |
| 倍网咨询-SF120 | 服务器管理 | `app="倍网咨询-SF120"` | verified | 2026-12-26 |
| TVW3800 | 媒体设备 | `app="TVW3800"` | verified | 2026-12-26 |
| DCX-3450 | 媒体设备 | `app="DCX-3450"` | verified | 2026-12-26 |
| DCX-3520 | 媒体设备 | `app="DCX-3520"` | verified | 2026-12-26 |
| ACAA考试系统登录 | 教育行业 | `app="ACAA考试系统登录"` | verified | 2026-12-26 |
| 乐智教育系统beta | 教育行业 | `app="乐智教育系统beta"` | verified | 2026-12-26 |
| ROMI在线培训系统 | 教育行业 | `app="ROMI在线培训系统"` | verified | 2026-12-26 |
| 迪奥信息-火眼洞察平台 | 企业云平台 | `app="迪奥信息-火眼洞察平台"` | verified | 2026-12-26 |
| oroCRM | CRM | `app="oroCRM"` | verified | 2026-12-26 |
| EMS-CRM-Login | CRM | `app="EMS-CRM-Login"` | verified | 2026-12-26 |
| GOT-CRM-Login | CRM | `app="GOT-CRM-Login"` | verified | 2026-12-26 |
| CISCO-4600 | 网络模块 | `app="CISCO-4600"` | verified | 2026-12-26 |
| ZTE-Access | 网络模块 | `app="ZTE-Access"` | verified | 2026-12-26 |
| MOXA-E1210 | 网络模块 | `app="MOXA-E1210"` | verified | 2026-12-26 |
| APERP | ERP | `app="APERP"` | verified | 2026-12-26 |
| 万物工业-ERP | ERP | `app="万物工业-ERP"` | verified | 2026-12-26 |
| 博库-医院在线考试系统 | ERP | `app="博库-医院在线考试系统"` | verified | 2026-12-26 |
| DBR-M190 | DVR | `app="DBR-M190"` | verified | 2026-12-26 |
| DBR-T350 | DVR | `app="DBR-T350"` | verified | 2026-12-26 |
| DBR-T450 | DVR | `app="DBR-T450"` | verified | 2026-12-26 |
| HIKVISION-iVMS-5000-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-5000-安防集成平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-7200-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-7200-安防集成平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-8310-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-8310-安防集成平台"` | verified | 2026-12-26 |
| ZTE-ZXV10-H118N | Modem | `app="ZTE-ZXV10-H118N"` | verified | 2026-12-26 |
| Cybertec-Series-1000 | Modem | `app="Cybertec-Series-1000"` | verified | 2026-12-26 |
| Cybertec-Series-2000 | Modem | `app="Cybertec-Series-2000"` | verified | 2026-12-26 |
| ASUS-FreeNas | NAS | `app="ASUS-FreeNas"` | verified | 2026-12-26 |
| Lenovo-LenovoEMC-ix4-300d | NAS | `app="Lenovo-LenovoEMC-ix4-300d"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST | NAS | `app="Raidweb-Maxtronic-Orion-410ST"` | verified | 2026-12-26 |
| 5D-BIM-工程项目总控系统 | 项目管理 | `app="5D-BIM-工程项目总控系统"` | verified | 2026-12-26 |
| e万行动-农村孤儿助养项目信息系统 | 项目管理 | `app="e万行动-农村孤儿助养项目信息系统"` | verified | 2026-12-26 |
| 中药煎药系统 | 医疗行业 | `app="中药煎药系统"` | verified | 2026-12-26 |
| HIS综合查询系统 | 医疗行业 | `app="HIS综合查询系统"` | verified | 2026-12-26 |
| 体检预约/查询系统 | 医疗行业 | `app="体检预约/查询系统"` | verified | 2026-12-26 |
| JUNIPer-SSG-350M | 安全网关 | `app="JUNIPer-SSG-350M"` | verified | 2026-12-26 |
| DELL-SonicWALL-SMA-400 | 安全网关 | `app="DELL-SonicWALL-SMA-400"` | verified | 2026-12-26 |
| DELL-SonicWALL-SMA-500v | 安全网关 | `app="DELL-SonicWALL-SMA-500v"` | verified | 2026-12-26 |
| Atop-SE5001A | 硬件服务器 | `app="Atop-SE5001A"` | verified | 2026-12-26 |
| Atop-SE5001-S2 | 硬件服务器 | `app="Atop-SE5001-S2"` | verified | 2026-12-26 |
| Atop-SE5001-S5N | 硬件服务器 | `app="Atop-SE5001-S5N"` | verified | 2026-12-26 |
| GW212 | 串口服务器 | `app="GW212"` | verified | 2026-12-26 |
| GW312 | 串口服务器 | `app="GW312"` | verified | 2026-12-26 |
| MOXA/UC7101 | 串口服务器 | `app="MOXA/UC7101"` | verified | 2026-12-26 |
| ESMTP | 邮件服务器 | `app="ESMTP"` | verified | 2026-12-26 |
| CloudMail | 邮件服务器 | `app="CloudMail"` | verified | 2026-12-26 |
| E-MailRelay | 邮件服务器 | `app="E-MailRelay"` | verified | 2026-12-26 |
| Cesar | FTP服务器 | `app="Cesar"` | verified | 2026-12-26 |
| AXIS-ftp | FTP服务器 | `app="AXIS-ftp"` | verified | 2026-12-26 |
| WinFtp服务器 | FTP服务器 | `app="WinFtp服务器"` | verified | 2026-12-26 |
| AVAYA-XTE240 | 视频会议 | `app="AVAYA-XTE240"` | verified | 2026-12-26 |
| Sony-PCS-1-Web-Control | 视频会议 | `app="Sony-PCS-1-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-11-Web-Control | 视频会议 | `app="Sony-PCS-11-Web-Control"` | verified | 2026-12-26 |
| UX绩效系统 | HR系统 | `app="UX绩效系统"` | verified | 2026-12-26 |
| HRIS招聘系统 | HR系统 | `app="HRIS招聘系统"` | verified | 2026-12-26 |
| 汇视星查寝考勤系统 | HR系统 | `app="汇视星查寝考勤系统"` | verified | 2026-12-26 |
| RapidSSL-Cert | SSL证书 | `app="RapidSSL-Cert"` | verified | 2026-12-26 |
| Apple-IST-CA-2-G1 | SSL证书 | `app="Apple-IST-CA-2-G1"` | verified | 2026-12-26 |
| WoTrus-OV-Server-CA | SSL证书 | `app="WoTrus-OV-Server-CA"` | verified | 2026-12-26 |
| SM-G900F | 其他终端 | `app="SM-G900F"` | verified | 2026-12-26 |
| SM-G955F | 其他终端 | `app="SM-G955F"` | verified | 2026-12-26 |
| OnePlus3 | 其他终端 | `app="OnePlus3"` | verified | 2026-12-26 |
| xen4 | 虚拟化 | `app="xen4"` | verified | 2026-12-26 |
| 易方-EfangVHost | 虚拟化 | `app="易方-EfangVHost"` | verified | 2026-12-26 |
| Docker-Enterprise | 虚拟化 | `app="Docker-Enterprise"` | verified | 2026-12-26 |
| 优制云 | 工业互联网行业 | `app="优制云"` | verified | 2026-12-26 |
| 工业主动防御系统 | 工业互联网行业 | `app="工业主动防御系统"` | verified | 2026-12-26 |
| 工业图纸比对系统 | 工业互联网行业 | `app="工业图纸比对系统"` | verified | 2026-12-26 |
| Aptproxy | 代理 | `app="Aptproxy"` | verified | 2026-12-26 |
| SQLiteManager | 数据库管理工具 | `app="SQLiteManager"` | verified | 2026-12-26 |
| MySQL-Control-Panel | 数据库管理工具 | `app="MySQL-Control-Panel"` | verified | 2026-12-26 |
| FileMakerPro/4.0 | 数据库管理工具 | `app="FileMakerPro/4.0"` | verified | 2026-12-26 |
| 3k运维系统 | 运维系统 | `app="3k运维系统"` | verified | 2026-12-26 |
| 运维支撑工作台 | 运维系统 | `app="运维支撑工作台"` | verified | 2026-12-26 |
| CORS运维系统 | 运维系统 | `app="CORS运维系统"` | verified | 2026-12-26 |
| Axous | 电商系统 | `app="Axous"` | verified | 2026-12-26 |
| ECMall | 电商系统 | `app="ECMall"` | verified | 2026-12-26 |
| buscape | 电商系统 | `app="buscape"` | verified | 2026-12-26 |
| IPSCAN设备 | 存储系统 | `app="IPSCAN设备"` | verified | 2026-12-26 |
| STORAGE-0000 | 存储系统 | `app="STORAGE-0000"` | verified | 2026-12-26 |
| 临岐供电所记录系统 | 电力行业 | `app="临岐供电所记录系统"` | verified | 2026-12-26 |
| 思源充电桩运营平台 | 电力行业 | `app="思源充电桩运营平台"` | verified | 2026-12-26 |
| 奥动电巴ASS系统 | 电力行业 | `app="奥动电巴ASS系统"` | verified | 2026-12-26 |
| D_Link-DP-100 | 打印服务器 | `app="D_Link-DP-100"` | verified | 2026-12-26 |
| D_Link-DP-301 | 打印服务器 | `app="D_Link-DP-301"` | verified | 2026-12-26 |
| D_Link-DP-302 | 打印服务器 | `app="D_Link-DP-302"` | verified | 2026-12-26 |
| 车次查询系统 | 交通行业 | `app="车次查询系统"` | verified | 2026-12-26 |
| 微信公交查询系统 | 交通行业 | `app="微信公交查询系统"` | verified | 2026-12-26 |
| 船舶网上申报系统 | 交通行业 | `app="船舶网上申报系统"` | verified | 2026-12-26 |
| Chatbox | 人工智能 | `app="Chatbox"` | verified | 2026-12-26 |
| CVAT-AI | 人工智能 | `app="CVAT-AI"` | verified | 2026-12-26 |
| Kotaemon | 人工智能 | `app="Kotaemon"` | verified | 2026-12-26 |
| Skylable-SX | 业务解决方案 | `app="Skylable-SX"` | verified | 2026-12-26 |
| 3DPrinterOS | 业务解决方案 | `app="3DPrinterOS"` | verified | 2026-12-26 |
| 碧海威L7云流控运营商版 | 业务解决方案 | `app="碧海威L7云流控运营商版"` | verified | 2026-12-26 |
| podPress | CMS插件 | `app="podPress"` | verified | 2026-12-26 |
| Pressflow | CMS插件 | `app="Pressflow"` | verified | 2026-12-26 |
| qTranslate | CMS插件 | `app="qTranslate"` | verified | 2026-12-26 |
| fibjs/0.10.0 | 前端库 | `app="fibjs/0.10.0"` | verified | 2026-11-02 |
| fibjs/0.11.0 | 前端库 | `app="fibjs/0.11.0"` | verified | 2026-11-02 |
| fibjs/0.12.0 | 前端库 | `app="fibjs/0.12.0"` | verified | 2026-11-02 |
| ASUS-PC | 台式机 | `app="ASUS-PC"` | verified | 2026-12-26 |
| Apple-iMac10,1 | 台式机 | `app="Apple-iMac10,1"` | verified | 2026-11-02 |
| Apple-iMac11,1 | 台式机 | `app="Apple-iMac11,1"` | verified | 2026-11-02 |
| Campbell_SCIENTIFIC-RCS-CR3000-WNM | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-WNM"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-WEP | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-WEP"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-VOU | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-VOU"` | verified | 2026-12-26 |
| xpe | 财务系统 | `app="xpe"` | verified | 2026-11-02 |
| 学校财务系统 | 财务系统 | `app="学校财务系统"` | verified | 2026-11-02 |
| 财务报销系统 | 财务系统 | `app="财务报销系统"` | verified | 2026-11-02 |
| Winconnection | UTM | `app="Winconnection"` | verified | 2026-12-26 |
| Hansol-NexG-VForce406 | UTM | `app="Hansol-NexG-VForce406"` | verified | 2026-12-26 |
| Hansol-NexG-VForce1406 | UTM | `app="Hansol-NexG-VForce1406"` | verified | 2026-12-26 |
| zkui | 其他企业应用 | `app="zkui"` | verified | 2026-11-02 |
| Wekan-开源看板 | 其他企业应用 | `app="Wekan-开源看板"` | verified | 2026-11-02 |
| CashFactory | 其他企业应用 | `app="CashFactory"` | verified | 2026-11-02 |
| HP-T310 | 其他服务器产品 | `app="HP-T310"` | verified | 2026-11-02 |
| AXIS-70U | 其他服务器产品 | `app="AXIS-70U"` | verified | 2026-12-26 |
| TBDev-YSE | 其他服务器产品 | `app="TBDev-YSE"` | verified | 2026-12-26 |
| 中国商品追溯防伪查询系统 | 政府行业 | `app="中国商品追溯防伪查询系统"` | verified | 2026-11-02 |
| 公共资源综合网上交易系统 | 政府行业 | `app="公共资源综合网上交易系统"` | verified | 2026-11-02 |
| 浙江省律师综合管理信息系统 | 政府行业 | `app="浙江省律师综合管理信息系统"` | verified | 2026-11-02 |
| 酷狗-CDN | CDN | `app="酷狗-CDN"` | verified | 2026-11-02 |
| L7Cache | CDN | `app="L7Cache"` | verified | 2026-11-02 |
| PokeCDN | CDN | `app="PokeCDN"` | verified | 2026-11-02 |
| PHP121 | 客服系统 | `app="PHP121"` | verified | 2026-11-02 |
| 68客服系统 | 客服系统 | `app="68客服系统"` | verified | 2026-11-02 |
| 花花网客服系统 | 客服系统 | `app="花花网客服系统"` | verified | 2026-11-02 |
| OvBB | 论坛社区 | `app="OvBB"` | verified | 2026-11-02 |
| TypePad | 论坛社区 | `app="TypePad"` | verified | 2026-11-02 |
| WiFiDog | 论坛社区 | `app="WiFiDog"` | verified | 2026-11-02 |
| 蓝盾-WAF | WAF | `app="蓝盾-WAF"` | verified | 2026-11-02 |
| 360-一启快 | WAF | `app="360-一启快"` | verified | 2026-12-26 |
| Teros-WAF | WAF | `app="Teros-WAF"` | verified | 2026-11-02 |
| GoAnywhere-6.2.4 | 文件管理 | `app="GoAnywhere-6.2.4"` | verified | 2026-11-02 |
| GoAnywhere-5.0.1 | 文件管理 | `app="GoAnywhere-5.0.1"` | verified | 2026-11-02 |
| GoAnywhere-5.3.2 | 文件管理 | `app="GoAnywhere-5.3.2"` | verified | 2026-11-02 |
| KVM-SV1042 | KVM切换器 | `app="KVM-SV1042"` | verified | 2026-12-26 |
| KVM-SV1204 | KVM切换器 | `app="KVM-SV1204"` | verified | 2026-12-26 |
| KVM-SV1242 | KVM切换器 | `app="KVM-SV1242"` | verified | 2026-12-26 |
| 统一认证系统 | 身份认证系统 | `app="统一认证系统"` | verified | 2026-11-02 |
| 连网认证系统 | 身份认证系统 | `app="连网认证系统"` | verified | 2026-11-02 |
| 芸台购统一认证系统 | 身份认证系统 | `app="芸台购统一认证系统"` | verified | 2026-11-02 |
| PIOLINK负载均衡 | 负载均衡 | `app="PIOLINK负载均衡"` | verified | 2026-11-02 |
| IQ3 | 嵌入式Web服务器 | `app="IQ3"` | verified | 2026-11-02 |
| NET-ARM-Web-Server | 嵌入式Web服务器 | `app="NET-ARM-Web-Server"` | verified | 2026-11-02 |
| Wireless-Product-Web-Server | 嵌入式Web服务器 | `app="Wireless-Product-Web-Server"` | verified | 2026-11-02 |
| NEC-LAVIE | 笔记本 | `app="NEC-LAVIE"` | verified | 2026-11-02 |
| NEC-NOTEPC | 笔记本 | `app="NEC-NOTEPC"` | verified | 2026-11-02 |
| FUJITSU-A573 | 笔记本 | `app="FUJITSU-A573"` | verified | 2026-12-26 |
| cgminer | 区块链 | `app="cgminer"` | verified | 2026-11-02 |
| 挖金后台管理系统 | 区块链 | `app="挖金后台管理系统"` | verified | 2026-11-02 |
| 区块链管理系统后台 | 区块链 | `app="区块链管理系统后台"` | verified | 2026-11-02 |
| 国舜文档管理系统 | 文档管理 | `app="国舜文档管理系统"` | verified | 2026-11-02 |
| FS-文件管理系统 | 文档管理 | `app="FS-文件管理系统"` | verified | 2026-11-02 |
| WBH-档案管理系统 | 文档管理 | `app="WBH-档案管理系统"` | verified | 2026-11-02 |
| FortiAnalyzer-VM | 日志分析系统 | `app="FortiAnalyzer-VM"` | verified | 2026-11-02 |
| Fortianalyzer-800B | 日志分析系统 | `app="Fortianalyzer-800B"` | verified | 2026-11-02 |
| FortiAnalyzer-200D | 日志分析系统 | `app="FortiAnalyzer-200D"` | verified | 2026-11-02 |
| Apple-Xserve-RAID | 存储管理 | `app="Apple-Xserve-RAID"` | verified | 2026-12-26 |
| NetApp-NetApp-Release-7.3.4 | 存储管理 | `app="NetApp-NetApp-Release-7.3.4"` | verified | 2026-12-26 |
| NetApp-NetApp-Release-7.2.2 | 存储管理 | `app="NetApp-NetApp-Release-7.2.2"` | verified | 2026-12-26 |
| 华铄云服务器 | 云计算 | `app="华铄云服务器"` | verified | 2026-11-02 |
| PL云服务系统 | 云计算 | `app="PL云服务系统"` | verified | 2026-12-26 |
| 尽职调查云服务 | 云计算 | `app="尽职调查云服务"` | verified | 2026-11-02 |
| frp | 黑客工具 | `app="frp"` | verified | 2026-11-02 |
| Mars | 黑客工具 | `app="Mars"` | verified | 2026-11-02 |
| Lanproxy | 黑客工具 | `app="Lanproxy"` | verified | 2026-11-02 |
| D_Link-DPF-500 | 流量管理 | `app="D_Link-DPF-500"` | verified | 2026-11-02 |
| InfiniStream-CDM | 流量管理 | `app="InfiniStream-CDM"` | verified | 2026-11-02 |
| cPanel-TraceWatch | 流量管理 | `app="cPanel-TraceWatch"` | verified | 2026-11-02 |
| 易分析 | 统计分析 | `app="易分析"` | verified | 2026-12-26 |
| 51la | 统计分析 | `app="51la"` | verified | 2026-12-26 |
| Mint | 统计分析 | `app="Mint"` | verified | 2026-11-02 |
| SegPub | 源代码管理 | `app="SegPub"` | verified | 2026-12-26 |
| WebGUI | 源代码管理 | `app="WebGUI"` | verified | 2026-11-02 |
| GitLab-Linux-Gitlab-2.6.32 | 源代码管理 | `app="GitLab-Linux-Gitlab-2.6.32"` | verified | 2026-11-02 |
| plesk-Onyx-17.5.3 | 托管平台 | `app="plesk-Onyx-17.5.3"` | verified | 2026-11-02 |
| plesk-Onyx-17.8.1 | 托管平台 | `app="plesk-Onyx-17.8.1"` | verified | 2026-11-02 |
| plesk-Onyx-17.8.2 | 托管平台 | `app="plesk-Onyx-17.8.2"` | verified | 2026-11-02 |
| 网络安全审计系统 | 安全审计 | `app="网络安全审计系统"` | verified | 2026-11-02 |
| 网络行为审计系统 | 安全审计 | `app="网络行为审计系统"` | verified | 2026-11-02 |
| 网御网络审计系统 | 安全审计 | `app="网御网络审计系统"` | verified | 2026-11-02 |
| 数字标牌管理系统 | 户外广告 | `app="数字标牌管理系统"` | verified | 2026-11-02 |
| DSS-数字标牌系统 | 户外广告 | `app="DSS-数字标牌系统"` | verified | 2026-12-26 |
| IPUB联网数字标牌平台 | 户外广告 | `app="IPUB联网数字标牌平台"` | verified | 2026-11-02 |
| UMG51 | UPS监控 | `app="UMG51"` | verified | 2026-12-26 |
| UMG60 | UPS监控 | `app="UMG60"` | verified | 2026-12-26 |
| UMG604 | UPS监控 | `app="UMG604"` | verified | 2026-12-26 |
| BOSS系统登录 | 电信、邮政行业 | `app="BOSS系统登录"` | verified | 2026-11-02 |
| 七宝MDR电话录音查询系统 | 电信、邮政行业 | `app="七宝MDR电话录音查询系统"` | verified | 2026-11-02 |
| ARRIS-DOCSIS-CMTS | 电信、邮政行业 | `app="ARRIS-DOCSIS-CMTS"` | verified | 2026-12-26 |
| 云堡垒机 | 堡垒机 | `app="云堡垒机"` | verified | 2026-11-02 |
| 丞风堡垒机 | 堡垒机 | `app="丞风堡垒机"` | verified | 2026-11-02 |
| 志愿警察查询系统 | 公安行业 | `app="志愿警察查询系统"` | verified | 2026-11-02 |
| 警务综合管理系统 | 公安行业 | `app="警务综合管理系统"` | verified | 2026-11-02 |
| 执行案件信息查询系统 | 公安行业 | `app="执行案件信息查询系统"` | verified | 2026-11-02 |
| SONY数字身份管理系统 | 访问控制系统 | `app="SONY数字身份管理系统"` | verified | 2026-11-02 |
| OTPPlus认证管理系统 | 访问控制系统 | `app="OTPPlus认证管理系统"` | verified | 2026-11-02 |
| SKFRM-人脸识别管理系统 | 访问控制系统 | `app="SKFRM-人脸识别管理系统"` | verified | 2026-11-02 |
| paas-web | Web-Service | `app="paas-web"` | verified | 2026-11-02 |
| 腾讯-Web-Server | Web-Service | `app="腾讯-Web-Server"` | verified | 2026-12-26 |
| eSolar-Cubo-Light | Web-Service | `app="eSolar-Cubo-Light"` | verified | 2026-12-26 |
| iMonitor-DND | 机房监控 | `app="iMonitor-DND"` | verified | 2026-12-26 |
| AVTECH-TemPageR-3E | 机房监控 | `app="AVTECH-TemPageR-3E"` | verified | 2026-11-02 |
| AVTECH-TemPageR-4E | 机房监控 | `app="AVTECH-TemPageR-4E"` | verified | 2026-11-02 |
| ipeer | 教学考试系统 | `app="ipeer"` | verified | 2026-11-02 |
| Judge0 | 教学考试系统 | `app="Judge0"` | verified | 2026-11-02 |
| TCExam | 教学考试系统 | `app="TCExam"` | verified | 2026-11-02 |
| 初始化京东云面板 | 云主机 | `app="初始化京东云面板"` | verified | 2026-12-26 |
| 云主机管理控制台 | 云主机 | `app="云主机管理控制台"` | verified | 2026-11-02 |
| 主机宝Linux版 | 云主机 | `app="主机宝Linux版"` | verified | 2026-11-02 |
| 默安主机安全防护系统 | 终端安全 | `app="默安主机安全防护系统"` | verified | 2026-11-02 |
| V8+终端安全系统Web控制台 | 终端安全 | `app="V8+终端安全系统Web控制台"` | verified | 2026-12-26 |
| 护卫神·主机大师-V3.0.0 | 终端安全 | `app="护卫神·主机大师-V3.0.0"` | verified | 2026-11-02 |
| WSTOOL | 漏洞扫描 | `app="WSTOOL"` | verified | 2026-12-26 |
| 铱迅漏洞扫描系统 | 漏洞扫描 | `app="铱迅漏洞扫描系统"` | verified | 2026-11-02 |
| 天镜脆弱性扫描与管理系统 | 漏洞扫描 | `app="天镜脆弱性扫描与管理系统"` | verified | 2026-11-02 |
| huddle | 协作产品 | `app="huddle"` | verified | 2026-12-26 |
| Blueprint | 协作产品 | `app="Blueprint"` | verified | 2026-11-02 |
| KVM坐席协作管理系统 | 协作产品 | `app="KVM坐席协作管理系统"` | verified | 2026-11-02 |
| DELL-UPS | UPS | `app="DELL-UPS"` | verified | 2026-12-26 |
| EATON-5P-650 | UPS | `app="EATON-5P-650"` | verified | 2026-11-02 |
| EATON-5P-750 | UPS | `app="EATON-5P-750"` | verified | 2026-11-02 |
| RaspberryPi#1 | 即插即用设备 | `app="RaspberryPi#1"` | verified | 2026-11-02 |
| RaspberryPi2-Engine | 即插即用设备 | `app="RaspberryPi2-Engine"` | verified | 2026-11-02 |
| raspberrypi-AstroBox | 即插即用设备 | `app="raspberrypi-AstroBox"` | verified | 2026-11-02 |
| 威胁情报类产品 | 威胁情报 | `app="威胁情报类产品"` | verified | 2026-11-02 |
| 威胁情报监控系统 | 威胁情报 | `app="威胁情报监控系统"` | verified | 2026-11-02 |
| 企业安全威胁感知系统 | 威胁情报 | `app="企业安全威胁感知系统"` | verified | 2026-11-02 |
| 资产证券化查询系统 | 金融行业 | `app="资产证券化查询系统"` | verified | 2026-11-02 |
| 保险高管在线培训系统 | 金融行业 | `app="保险高管在线培训系统"` | verified | 2026-11-02 |
| 承保理赔信息查询系统 | 金融行业 | `app="承保理赔信息查询系统"` | verified | 2026-11-02 |
| LD5200 | 数据防丢失 | `app="LD5200"` | verified | 2026-12-26 |
| LD2100 | 数据防丢失 | `app="LD2100"` | verified | 2026-12-26 |
| 天融信数据防泄漏系统 | 数据防丢失 | `app="天融信数据防泄漏系统"` | verified | 2026-11-02 |
| 网御-APT | IDS | `app="网御-APT"` | verified | 2026-12-26 |
| HUAWEI-NIP2050 | IDS | `app="HUAWEI-NIP2050"` | verified | 2026-12-26 |
| HUAWEI-NIP5000I | IDS | `app="HUAWEI-NIP5000I"` | verified | 2026-12-26 |
| Cryptlib | 安全软件 | `app="Cryptlib"` | verified | 2026-12-26 |
| globaleaks | 安全软件 | `app="globaleaks"` | verified | 2026-12-26 |
| ESET-NOD32 | 安全软件 | `app="ESET-NOD32"` | verified | 2026-12-26 |
| TinyDNS | DNS服务器 | `app="TinyDNS"` | verified | 2026-11-02 |
| 360-安全DNS | DNS服务器 | `app="360-安全DNS"` | verified | 2026-11-02 |
| wddns智能DNS管理系统 | DNS服务器 | `app="wddns智能DNS管理系统"` | verified | 2026-12-26 |
| SUCURi | 网站云防护 | `app="SUCURi"` | verified | 2026-12-26 |
| 360wzws | 网站云防护 | `app="360wzws"` | verified | 2026-12-26 |
| 安恒信息-云防护 | 网站云防护 | `app="安恒信息-云防护"` | verified | 2026-12-26 |
| 門禁差勤管理系統 | 门禁系统 | `app="門禁差勤管理系統"` | verified | 2026-12-26 |
| 七友-CYT-200SC | 门禁系统 | `app="七友-CYT-200SC"` | verified | 2026-12-26 |
| 创思软件-门禁视频管理系统 | 门禁系统 | `app="创思软件-门禁视频管理系统"` | verified | 2026-12-26 |
| 聚城物业管理软件 | 房地产行业 | `app="聚城物业管理软件"` | verified | 2026-12-26 |
| 银亿物业综合管理系统 | 房地产行业 | `app="银亿物业综合管理系统"` | verified | 2026-12-26 |
| 住房保障综合管理系统 | 房地产行业 | `app="住房保障综合管理系统"` | verified | 2026-12-26 |
| 即插即用设备 | 嵌入式服务器 | `app="即插即用设备"` | verified | 2026-12-26 |
| newweb | 嵌入式服务器 | `app="newweb"` | verified | 2026-12-26 |
| TCS-QD2040 | 嵌入式服务器 | `app="TCS-QD2040"` | verified | 2026-12-26 |
| 数据库审计系统 | 数据库审计 | `app="数据库审计系统"` | verified | 2026-12-26 |
| 建行云数据库审计系统 | 数据库审计 | `app="建行云数据库审计系统"` | verified | 2026-12-26 |
| 数据库审计系统UDB | 数据库审计 | `app="数据库审计系统UDB"` | verified | 2026-12-26 |
| 保险 | 关键信息基础设施 | `app="保险"` | verified | 2026-12-26 |
| 机场 | 关键信息基础设施 | `app="机场"` | verified | 2026-12-26 |
| 核电 | 关键信息基础设施 | `app="核电"` | verified | 2026-12-26 |
| 360私有云杀毒管理系统 | 防病毒 | `app="360私有云杀毒管理系统"` | verified | 2026-12-26 |
| 网御星云-防病毒网关系统 | 防病毒 | `app="网御星云-防病毒网关系统"` | verified | 2026-12-26 |
| 魔盾邮件安全 | 邮件安全 | `app="魔盾邮件安全"` | verified | 2026-12-26 |
| KILL邮件安全网关 | 邮件安全 | `app="KILL邮件安全网关"` | verified | 2026-12-26 |
| 网御邮件安全管理系统 | 邮件安全 | `app="网御邮件安全管理系统"` | verified | 2026-12-26 |
| 惠动科技-裂变宝 | SaaS平台 | `app="惠动科技-裂变宝"` | verified | 2026-12-26 |
| Atlantis | SaaS平台 | `app="Atlantis"` | verified | 2026-12-26 |
| 亿美软通-B/S满意通 | SaaS平台 | `app="亿美软通-B/S满意通"` | verified | 2026-11-02 |
| 金电网安网站安全监测系统 | 安全检测平台 | `app="金电网安网站安全监测系统"` | verified | 2026-12-26 |
| 南网数字-蜜罐远程布防系统 | 安全检测平台 | `app="南网数字-蜜罐远程布防系统"` | verified | 2026-12-26 |
| LogRhythm-公司产品 | 安全检测平台 | `app="LogRhythm-公司产品"` | verified | 2026-12-26 |
| mantis | 问题单管理 | `app="mantis"` | verified | 2026-12-26 |
| AI问题管理系统 | 问题单管理 | `app="AI问题管理系统"` | verified | 2026-12-26 |
| BUG提交管理系统 | 问题单管理 | `app="BUG提交管理系统"` | verified | 2026-12-26 |
| PSI | 开发模板 | `app="PSI"` | verified | 2026-12-26 |
| AChat | 开发模板 | `app="AChat"` | verified | 2026-12-26 |
| Namazu | 开发模板 | `app="Namazu"` | verified | 2026-12-26 |
| ModLogAn | 日志分析 | `app="ModLogAn"` | verified | 2026-12-26 |
| 锐捷-大数据安全平台 | 日志分析 | `app="锐捷-大数据安全平台"` | verified | 2026-12-26 |
| 建恒信安-日志审计系统 | 日志分析 | `app="建恒信安-日志审计系统"` | verified | 2026-12-26 |
| Spring-GW | 应用网关 | `app="Spring-GW"` | verified | 2026-12-26 |
| 指掌易-零信任·SDP安全网关 | 应用网关 | `app="指掌易-零信任·SDP安全网关"` | verified | 2026-12-26 |
| adriver | 广告联盟 | `app="adriver"` | verified | 2026-12-26 |
| RevSense | 广告联盟 | `app="RevSense"` | verified | 2026-12-26 |
| seeyoo广告机 | 广告联盟 | `app="seeyoo广告机"` | verified | 2026-12-26 |
| phpATM | 安全文件传输 | `app="phpATM"` | verified | 2026-12-26 |
| 镭速-文件传输系统 | 安全文件传输 | `app="镭速-文件传输系统"` | verified | 2026-12-26 |
| CData-RSSBus | 安全文件传输 | `app="CData-RSSBus"` | verified | 2026-12-26 |
| TMG165 | 代理服务器 | `app="TMG165"` | verified | 2026-12-26 |
| GUI-PROXY | 代理服务器 | `app="GUI-PROXY"` | verified | 2026-12-26 |
| Proxomitron | 代理服务器 | `app="Proxomitron"` | verified | 2026-12-26 |
| AW-DDOS | 抗DDOS | `app="AW-DDOS"` | verified | 2026-12-26 |
| AntiDDoS | 抗DDOS | `app="AntiDDoS"` | verified | 2026-12-26 |
| FortiDDoS | 抗DDOS | `app="FortiDDoS"` | verified | 2026-12-26 |
| 入侵防御系统 | IPS | `app="入侵防御系统"` | verified | 2026-11-02 |
| 天清入侵防御系统 | IPS | `app="天清入侵防御系统"` | verified | 2026-11-02 |
| 捷普入侵防御系统 | IPS | `app="捷普入侵防御系统"` | verified | 2026-11-02 |
| 神马-站长平台 | 站长平台 | `app="神马-站长平台"` | verified | 2026-12-26 |
| 360-站长平台 | 站长平台 | `app="360-站长平台"` | verified | 2026-12-26 |
| Baidu-站长平台 | 站长平台 | `app="Baidu-站长平台"` | verified | 2026-12-26 |
| D01-探针 | 网络空间测绘 | `app="D01-探针"` | verified | 2026-12-26 |
| 观星-观星台 | 网络空间测绘 | `app="观星-观星台"` | verified | 2026-12-26 |
| 奇安信-全球鹰 | 网络空间测绘 | `app="奇安信-全球鹰"` | verified | 2026-12-26 |
| 网神-光闸 | 网闸 | `app="网神-光闸"` | verified | 2026-12-26 |
| 安全隔离与交换信息系统 | 网闸 | `app="安全隔离与交换信息系统"` | verified | 2026-12-26 |
| 辰锐信息-单向传输系统 | 网闸 | `app="辰锐信息-单向传输系统"` | verified | 2026-12-26 |
| USR-DR801 | 工业路由器 | `app="USR-DR801"` | verified | 2026-12-26 |
| TOPTEL-RG2000-M | 工业路由器 | `app="TOPTEL-RG2000-M"` | verified | 2026-12-26 |
| TOPTEL-RG2000-V8 | 工业路由器 | `app="TOPTEL-RG2000-V8"` | verified | 2026-12-26 |
| Censura | 帮助系统 | `app="Censura"` | verified | 2026-12-26 |
| HelpDocs | 帮助系统 | `app="HelpDocs"` | verified | 2026-12-26 |
| Yearning | 帮助系统 | `app="Yearning"` | verified | 2026-12-26 |
| 优阅数字图书馆 | 数字出版 | `app="优阅数字图书馆"` | verified | 2026-12-26 |
| posterous | 数字出版 | `app="posterous"` | verified | 2026-12-26 |
| OpenNemas | 数字出版 | `app="OpenNemas"` | verified | 2026-12-26 |
| XGIMI-H1S | 投影仪 | `app="XGIMI-H1S"` | verified | 2026-12-26 |
| BenQ-W3000 | 投影仪 | `app="BenQ-W3000"` | verified | 2026-12-26 |
| BenQ-W1070 | 投影仪 | `app="BenQ-W1070"` | verified | 2026-12-26 |
| BackupPC | 专用设备 | `app="BackupPC"` | verified | 2026-12-26 |
| ABB-SREA-01 | 专用设备 | `app="ABB-SREA-01"` | verified | 2026-12-26 |
| V_SOL-V1600G2B | 专用设备 | `app="V_SOL-V1600G2B"` | verified | 2026-12-26 |
| NSFOCUS-零信任 | 零信任 | `app="NSFOCUS-零信任"` | verified | 2026-12-26 |
| SANGFOR-aTrust | 零信任 | `app="SANGFOR-aTrust"` | verified | 2026-12-26 |
| 奇安信-网神零信任身份服务系统 | 零信任 | `app="奇安信-网神零信任身份服务系统"` | verified | 2026-12-26 |
| 网页防篡改系统 | 防篡改系统 | `app="网页防篡改系统"` | verified | 2026-12-26 |
| 天翼云-网页防篡改系统 | 防篡改系统 | `app="天翼云-网页防篡改系统"` | verified | 2026-12-26 |
| 天融信-网页防篡改系统 | 防篡改系统 | `app="天融信-网页防篡改系统"` | verified | 2026-12-26 |
| ujian | 分享模块 | `app="ujian"` | verified | 2026-12-26 |
| Clicky | 分享模块 | `app="Clicky"` | verified | 2026-12-26 |
| jiathis | 分享模块 | `app="jiathis"` | verified | 2026-12-26 |
| mi-Naftis | docker管理 | `app="mi-Naftis"` | verified | 2026-12-26 |
| Canon-TS8330 | 扫描仪 | `app="Canon-TS8330"` | verified | 2026-12-26 |
| Canon-TS5000-series | 扫描仪 | `app="Canon-TS5000-series"` | verified | 2026-12-26 |
| Canon-TS6000-series | 扫描仪 | `app="Canon-TS6000-series"` | verified | 2026-12-26 |
| 网神-数据自动导入系统 | 物理隔离 | `app="网神-数据自动导入系统"` | verified | 2026-12-26 |
| 联软科技-UniNXG | 物理隔离 | `app="联软科技-UniNXG"` | verified | 2026-12-26 |
| H3C-安全隔离与信息交换系统 | 物理隔离 | `app="H3C-安全隔离与信息交换系统"` | verified | 2026-12-26 |
| UFax2-产品 | 传真 | `app="UFax2-产品"` | verified | 2026-12-26 |
| Myfax-公司产品 | 传真 | `app="Myfax-公司产品"` | verified | 2026-12-26 |
| 汉元-万发传真服务器 | 传真 | `app="汉元-万发传真服务器"` | verified | 2026-12-26 |
| CS_TimeClock | 指纹识别 | `app="CS_TimeClock"` | verified | 2026-12-26 |
| Dr.ID-門禁考勤系統 | 指纹识别 | `app="Dr.ID-門禁考勤系統"` | verified | 2026-12-26 |
| ZK-Web-Server | 指纹识别 | `app="ZK-Web-Server"` | verified | 2026-12-26 |
| 加油卡系统 | 石油行业 | `app="加油卡系统"` | verified | 2026-12-26 |
| 加油站管理系统 | 石油行业 | `app="加油站管理系统"` | verified | 2026-12-26 |
| 中石化加油卡查询系统 | 石油行业 | `app="中石化加油卡查询系统"` | verified | 2026-12-26 |
| VB后门 | 后门 | `app="VB后门"` | verified | 2026-12-26 |
| ASP大马 | 后门 | `app="ASP大马"` | verified | 2026-12-26 |
| JSP大马 | 后门 | `app="JSP大马"` | verified | 2026-12-26 |
| ivanti-VTM | 应用交付 | `app="ivanti-VTM"` | verified | 2026-12-26 |
| BROADCOM-VTM | 应用交付 | `app="BROADCOM-VTM"` | verified | 2026-12-26 |
| FORTINET-FortiGSLB | 应用交付 | `app="FORTINET-FortiGSLB"` | verified | 2026-12-26 |
| FUSHIONPBX | PBX | `app="FUSHIONPBX"` | verified | 2026-12-26 |
| OpenVox-PBX | PBX | `app="OpenVox-PBX"` | verified | 2026-12-26 |
| Asterisk-PBX | PBX | `app="Asterisk-PBX"` | verified | 2026-12-26 |
| 东方世纪-东方祥云 | 水解决方案 | `app="东方世纪-东方祥云"` | verified | 2026-12-26 |
| HEDA-智慧水务 | 水解决方案 | `app="HEDA-智慧水务"` | verified | 2026-12-26 |
| InfoMaster-产品 | 水解决方案 | `app="InfoMaster-产品"` | verified | 2026-12-26 |
| 干扰资产 | 干扰类数据 | `app="干扰资产"` | verified | 2026-12-26 |
| 借贷-规则 | 干扰类数据 | `app="借贷-规则"` | verified | 2026-12-26 |
| Goploy | 持续集成和交付 | `app="Goploy"` | verified | 2026-12-26 |
| Airbyte-Integration-Platform | 持续集成和交付 | `app="Airbyte-Integration-Platform"` | verified | 2026-12-26 |
| 中电福富-安全基线管理 | 安全基线 | `app="中电福富-安全基线管理"` | verified | 2026-12-26 |
| Facebook-Error | 官网 | `app="Facebook-Error"` | verified | 2026-12-26 |
| SANGFOR上网行为管理 | 上网行为管理系统 | `app="SANGFOR上网行为管理"` | verified | 2026-11-02 |
| SANGFOR-上网优化管理 | 上网行为管理系统 | `app="SANGFOR-上网优化管理"` | verified | 2026-12-26 |
| SANGFOR-行为感知系统 | 上网行为管理系统 | `app="SANGFOR-行为感知系统"` | verified | 2026-11-02 |
| EMS-ENTRYCOM | 其他类型 | `app="EMS-ENTRYCOM"` | verified | 2026-12-26 |
| Cachelogic-Expired-Domains-Script | 其他类型 | `app="Cachelogic-Expired-Domains-Script"` | verified | 2026-12-26 |
| cApexWEB | 其他类型 | `app="cApexWEB"` | verified | 2026-12-26 |
| ISC-SCADA-Service | 其他类型 | `app="ISC-SCADA-Service"` | verified | 2026-12-26 |
| CF-Image-Hosting-Script | 其他类型 | `app="CF-Image-Hosting-Script"` | verified | 2026-12-26 |
| enVision | 其他类型 | `app="enVision"` | verified | 2026-12-26 |
| lynxspring_JENEsys | 其他类型 | `app="lynxspring_JENEsys"` | verified | 2026-12-26 |
| Advanced-Image-Hosting-Script | 其他类型 | `app="Advanced-Image-Hosting-Script"` | verified | 2026-12-26 |
| AD_RS设备 | 其他类型 | `app="AD_RS设备"` | verified | 2026-12-26 |
| AllNewsManagerNET | 其他类型 | `app="AllNewsManagerNET"` | verified | 2026-12-26 |
| Fizmez-Web-Server | Web服务器 | `app="Fizmez-Web-Server"` | verified | 2026-12-26 |
| Microsoft-IIS10 | Web服务器 | `app="Microsoft-IIS10"` | verified | 2026-12-26 |
| Microsoft-IIS10.5 | Web服务器 | `app="Microsoft-IIS10.5"` | verified | 2026-12-26 |
| Microsoft-IIS6.0 | Web服务器 | `app="Microsoft-IIS6.0"` | verified | 2026-12-26 |
| Microsoft-IIS7.0 | Web服务器 | `app="Microsoft-IIS7.0"` | verified | 2026-12-26 |
| Microsoft-IIS7.5 | Web服务器 | `app="Microsoft-IIS7.5"` | verified | 2026-12-26 |
| Microsoft-IIS8.5 | Web服务器 | `app="Microsoft-IIS8.5"` | verified | 2026-12-26 |
| TodayMail2.3.0 | 邮件系统 | `app="TodayMail2.3.0"` | verified | 2026-12-26 |
| AXIS-Mail | 邮件系统 | `app="AXIS-Mail"` | verified | 2026-12-26 |
| DELL-Winmail | 邮件系统 | `app="DELL-Winmail"` | verified | 2026-12-26 |
| Speed-Mailer | 邮件系统 | `app="Speed-Mailer"` | verified | 2026-12-26 |
| Atmail-Atmail | 邮件系统 | `app="Atmail-Atmail"` | verified | 2026-12-26 |
| HelloMails-HelloMail | 邮件系统 | `app="HelloMails-HelloMail"` | verified | 2026-12-26 |
| 傲通网络-mailwalk | 邮件系统 | `app="傲通网络-mailwalk"` | verified | 2026-12-26 |
| Canon-LBP7200C | 打印或复印机 | `app="Canon-LBP7200C"` | verified | 2026-12-26 |
| Lenovo-NC-8700h | 打印或复印机 | `app="Lenovo-NC-8700h"` | verified | 2026-12-26 |
| brother-4150CDN | 打印或复印机 | `app="brother-4150CDN"` | verified | 2026-12-26 |
| brother-5350DN | 打印或复印机 | `app="brother-5350DN"` | verified | 2026-12-26 |
| Lenovo-LJ2650 | 打印或复印机 | `app="Lenovo-LJ2650"` | verified | 2026-12-26 |
| Canon-LBP7100Cn | 打印或复印机 | `app="Canon-LBP7100Cn"` | verified | 2026-12-26 |
| brother-5390DN | 打印或复印机 | `app="brother-5390DN"` | verified | 2026-12-26 |
| iball-W4GX150N | 路由器 | `app="iball-W4GX150N"` | verified | 2026-12-26 |
| iball-WRX300N | 路由器 | `app="iball-WRX300N"` | verified | 2026-12-26 |
| PLANET-WNRT-627 | 路由器 | `app="PLANET-WNRT-627"` | verified | 2026-12-26 |
| LINKSYS-WAG160Nv2B | 路由器 | `app="LINKSYS-WAG160Nv2B"` | verified | 2026-12-26 |
| LINKSYS-WAG200GB | 路由器 | `app="LINKSYS-WAG200GB"` | verified | 2026-12-26 |
| LINKSYS-WAG300N | 路由器 | `app="LINKSYS-WAG300N"` | verified | 2026-12-26 |
| LINKSYS-WAG54GSB | 路由器 | `app="LINKSYS-WAG54GSB"` | verified | 2026-12-26 |
| eDirectory | 其他组件 | `app="eDirectory"` | verified | 2026-12-26 |
| iGiveTest | 其他组件 | `app="iGiveTest"` | verified | 2026-12-26 |
| LiquidGIS | 其他组件 | `app="LiquidGIS"` | verified | 2026-12-26 |
| Buddy-Zone | 其他组件 | `app="Buddy-Zone"` | verified | 2026-12-26 |
| Atomic-Photo-Album | 其他组件 | `app="Atomic-Photo-Album"` | verified | 2026-12-26 |
| gCards | 其他组件 | `app="gCards"` | verified | 2026-12-26 |
| iframe | 其他组件 | `app="iframe"` | verified | 2026-12-26 |
| Inktomi-Search | 其他组件 | `app="Inktomi-Search"` | verified | 2026-12-26 |
| phpinfo | 其他组件 | `app="phpinfo"` | verified | 2026-12-26 |
| Oracle-EBusiness | 数据库 | `app="Oracle-EBusiness"` | verified | 2026-12-26 |
| teradata-公司产品 | 数据库 | `app="teradata-公司产品"` | verified | 2026-12-26 |
| MangoSync | 数据库 | `app="MangoSync"` | verified | 2026-12-26 |
| PeeringDB | 数据库 | `app="PeeringDB"` | verified | 2026-12-26 |
| Aiven-Aiven-Grafana | 数据库 | `app="Aiven-Aiven-Grafana"` | verified | 2026-12-26 |
| Redis-Labs-Enterprise-Database | 数据库 | `app="Redis-Labs-Enterprise-Database"` | verified | 2026-12-26 |
| atlasDB | 数据库 | `app="atlasDB"` | verified | 2026-12-26 |
| eXist-db-Open-Source-Native-XML-Database | 数据库 | `app="eXist-db-Open-Source-Native-XML-Database"` | verified | 2026-12-26 |
| InfluxDB-Admin-Interface | 数据库 | `app="InfluxDB-Admin-Interface"` | verified | 2026-12-26 |
| Neo4j-Aura | 数据库 | `app="Neo4j-Aura"` | verified | 2026-12-26 |
| D_Link-DCS-2100+ | 视频监控 | `app="D_Link-DCS-2100+"` | verified | 2026-12-26 |
| D_Link-DCS-2100G | 视频监控 | `app="D_Link-DCS-2100G"` | verified | 2026-12-26 |
| D_Link-DCS-2100G-O | 视频监控 | `app="D_Link-DCS-2100G-O"` | verified | 2026-12-26 |
| D_Link-DCS-2120-1 | 视频监控 | `app="D_Link-DCS-2120-1"` | verified | 2026-12-26 |
| D_Link-DCS-2210L | 视频监控 | `app="D_Link-DCS-2210L"` | verified | 2026-12-26 |
| D_Link-DCS-2230L | 视频监控 | `app="D_Link-DCS-2230L"` | verified | 2026-12-26 |
| D_Link-DCS-3010 | 视频监控 | `app="D_Link-DCS-3010"` | verified | 2026-12-26 |
| Microsoft-Windows-32bit | 操作系统 | `app="Microsoft-Windows-32bit"` | verified | 2026-12-26 |
| Microsoft-Windows-64bit | 操作系统 | `app="Microsoft-Windows-64bit"` | verified | 2026-12-26 |
| NS-BSD-F25-XD058410600901 | 操作系统 | `app="NS-BSD-F25-XD058410600901"` | verified | 2026-12-26 |
| NS-BSD-F25-XD818720800606 | 操作系统 | `app="NS-BSD-F25-XD818720800606"` | verified | 2026-12-26 |
| NS-BSD-NG1KXA2D0I00133 | 操作系统 | `app="NS-BSD-NG1KXA2D0I00133"` | verified | 2026-12-26 |
| NS-BSD-SN200A14J0945A7 | 操作系统 | `app="NS-BSD-SN200A14J0945A7"` | verified | 2026-12-26 |
| NS-BSD-SN200A36JA493A7 | 操作系统 | `app="NS-BSD-SN200A36JA493A7"` | verified | 2026-12-26 |
| AlstraSoft-EPay-Enterprise | CMS | `app="AlstraSoft-EPay-Enterprise"` | verified | 2026-12-26 |
| AnanyooCMS | CMS | `app="AnanyooCMS"` | verified | 2026-12-26 |
| Energine | CMS | `app="Energine"` | verified | 2026-12-26 |
| chillyCMS | CMS | `app="chillyCMS"` | verified | 2026-12-26 |
| CafeEngine | CMS | `app="CafeEngine"` | verified | 2026-12-26 |
| Chamilo | CMS | `app="Chamilo"` | verified | 2026-12-26 |
| ClanSphere | CMS | `app="ClanSphere"` | verified | 2026-12-26 |
| ZYXEL-ES-2108-F | 交换机 | `app="ZYXEL-ES-2108-F"` | verified | 2026-12-26 |
| ZYXEL-ES-2108-G | 交换机 | `app="ZYXEL-ES-2108-G"` | verified | 2026-12-26 |
| ZYXEL-ES-2108-LC | 交换机 | `app="ZYXEL-ES-2108-LC"` | verified | 2026-12-26 |
| ZYXEL-ES-2108PWR | 交换机 | `app="ZYXEL-ES-2108PWR"` | verified | 2026-12-26 |
| ZYXEL-ES-3024 | 交换机 | `app="ZYXEL-ES-3024"` | verified | 2026-12-26 |
| ZYXEL-ES-3124 | 交换机 | `app="ZYXEL-ES-3124"` | verified | 2026-12-26 |
| ZYXEL-ES-3124-4F | 交换机 | `app="ZYXEL-ES-3124-4F"` | verified | 2026-12-26 |
| TP_LINK-Wireless-TL-WR940N/WR941ND | ADSL | `app="TP_LINK-Wireless-TL-WR940N/WR941ND"` | verified | 2026-12-26 |
| TP_LINK-Wireless-TL-WR841N | ADSL | `app="TP_LINK-Wireless-TL-WR841N"` | verified | 2026-12-26 |
| TP_LINK-TL-WR2543ND | ADSL | `app="TP_LINK-TL-WR2543ND"` | verified | 2026-12-26 |
| TP_LINK-TD-8816-1.0 | ADSL | `app="TP_LINK-TD-8816-1.0"` | verified | 2026-12-26 |
| TP_LINK-TD-8816-2.0 | ADSL | `app="TP_LINK-TD-8816-2.0"` | verified | 2026-12-26 |
| TP_LINK-TD-8817-2.0 | ADSL | `app="TP_LINK-TD-8817-2.0"` | verified | 2026-12-26 |
| TP_LINK-TD-W8901G-3.0 | ADSL | `app="TP_LINK-TD-W8901G-3.0"` | verified | 2026-12-26 |
| DELL-Isilon-OneFS-DNALinkLabs | 网络设备操作系统 | `app="DELL-Isilon-OneFS-DNALinkLabs"` | verified | 2026-12-26 |
| DELL-Isilon-OneFS-isi-power | 网络设备操作系统 | `app="DELL-Isilon-OneFS-isi-power"` | verified | 2026-12-26 |
| DELL-Isilon-OneFS-TMCGEO001C | 网络设备操作系统 | `app="DELL-Isilon-OneFS-TMCGEO001C"` | verified | 2026-12-26 |
| Broadband-Network-OS-1.0.8.8.C5 | 网络设备操作系统 | `app="Broadband-Network-OS-1.0.8.8.C5"` | verified | 2026-12-26 |
| Broadband-Network-OS-1.0.8.8.C4 | 网络设备操作系统 | `app="Broadband-Network-OS-1.0.8.8.C4"` | verified | 2026-12-26 |
| Broadband-Network-OS-1.0.8.10.C12 | 网络设备操作系统 | `app="Broadband-Network-OS-1.0.8.10.C12"` | verified | 2026-12-26 |
| Broadband-Network-OS-1.0.1.8.C16 | 网络设备操作系统 | `app="Broadband-Network-OS-1.0.1.8.C16"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-900e | 网关 | `app="ADTRAN-Total-Access-900e"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-908 | 网关 | `app="ADTRAN-Total-Access-908"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-912 | 网关 | `app="ADTRAN-Total-Access-912"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-916 | 网关 | `app="ADTRAN-Total-Access-916"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-916e | 网关 | `app="ADTRAN-Total-Access-916e"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-924 | 网关 | `app="ADTRAN-Total-Access-924"` | verified | 2026-12-26 |
| ADTRAN-Total-Access-924e | 网关 | `app="ADTRAN-Total-Access-924e"` | verified | 2026-12-26 |
| Lantronix-EDS1100 | 远程管理 | `app="Lantronix-EDS1100"` | verified | 2026-12-26 |
| Lantronix-EDS2100 | 远程管理 | `app="Lantronix-EDS2100"` | verified | 2026-12-26 |
| Lantronix-EDS4100 | 远程管理 | `app="Lantronix-EDS4100"` | verified | 2026-12-26 |
| Lantronix-EPS2-100 | 远程管理 | `app="Lantronix-EPS2-100"` | verified | 2026-12-26 |
| Lantronix-ETS16PR | 远程管理 | `app="Lantronix-ETS16PR"` | verified | 2026-12-26 |
| Lantronix-ETS8P | 远程管理 | `app="Lantronix-ETS8P"` | verified | 2026-12-26 |
| Lantronix-EDS16PR | 远程管理 | `app="Lantronix-EDS16PR"` | verified | 2026-12-26 |
| Lantronix-UDS2100 | 远程管理 | `app="Lantronix-UDS2100"` | verified | 2026-12-26 |
| HUAWEI-B683V | 企业管理 | `app="HUAWEI-B683V"` | verified | 2026-12-26 |
| HUAWEI-HG520 | 企业管理 | `app="HUAWEI-HG520"` | verified | 2026-12-26 |
| Utopia-News-Pro | 企业管理 | `app="Utopia-News-Pro"` | verified | 2026-12-26 |
| Unitrends | 企业管理 | `app="Unitrends"` | verified | 2026-12-26 |
| TELESTAR-IPCC | 企业管理 | `app="TELESTAR-IPCC"` | verified | 2026-12-26 |
| Levi,-Ray-&-Shoup-Cirrato | 企业管理 | `app="Levi,-Ray-&-Shoup-Cirrato"` | verified | 2026-12-26 |
| publicfile | 企业管理 | `app="publicfile"` | verified | 2026-12-26 |
| Socorro | 软件工具 | `app="Socorro"` | verified | 2026-12-26 |
| th-ERP | 软件工具 | `app="th-ERP"` | verified | 2026-12-26 |
| Tine-2 | 软件工具 | `app="Tine-2"` | verified | 2026-12-26 |
| Web-Calendar-System | 软件工具 | `app="Web-Calendar-System"` | verified | 2026-12-26 |
| WSN-Classifieds | 软件工具 | `app="WSN-Classifieds"` | verified | 2026-12-26 |
| WSN-Directory | 软件工具 | `app="WSN-Directory"` | verified | 2026-12-26 |
| WSN-Forum | 软件工具 | `app="WSN-Forum"` | verified | 2026-12-26 |
| WSN-Gallery | 软件工具 | `app="WSN-Gallery"` | verified | 2026-12-26 |
| WSN-Links | 软件工具 | `app="WSN-Links"` | verified | 2026-12-26 |
| CISCO-4-Port-VPN-Router | VPN | `app="CISCO-4-Port-VPN-Router"` | verified | 2026-12-26 |
| H3C-SecPath-F1000 | VPN | `app="H3C-SecPath-F1000"` | verified | 2026-12-26 |
| LINKSYS-LRT214-Gigabit-VPN | VPN | `app="LINKSYS-LRT214-Gigabit-VPN"` | verified | 2026-12-26 |
| LINKSYS-LRT224-Dual-WAN-Gigabit-VPN | VPN | `app="LINKSYS-LRT224-Dual-WAN-Gigabit-VPN"` | verified | 2026-12-26 |
| MPSec-VPN3030E | VPN | `app="MPSec-VPN3030E"` | verified | 2026-12-26 |
| MPSec-VPN3030S | VPN | `app="MPSec-VPN3030S"` | verified | 2026-12-26 |
| MPSec-VPN3030 | VPN | `app="MPSec-VPN3030"` | verified | 2026-12-26 |
| CISCO-RV0041-VPN-Router | VPN | `app="CISCO-RV0041-VPN-Router"` | verified | 2026-12-26 |
| CISCO-216-RV042-v1 | VPN | `app="CISCO-216-RV042-v1"` | verified | 2026-12-26 |
| CISCO-231-RV042 | VPN | `app="CISCO-231-RV042"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-26ZP2 | 智能家居 | `app="TOSHIBA-REGZA-26ZP2"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-32RB2 | 智能家居 | `app="TOSHIBA-REGZA-32RB2"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-32S5 | 智能家居 | `app="TOSHIBA-REGZA-32S5"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-32S7 | 智能家居 | `app="TOSHIBA-REGZA-32S7"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-32ZP2 | 智能家居 | `app="TOSHIBA-REGZA-32ZP2"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-37Z2 | 智能家居 | `app="TOSHIBA-REGZA-37Z2"` | verified | 2026-12-26 |
| TOSHIBA-REGZA-37Z3 | 智能家居 | `app="TOSHIBA-REGZA-37Z3"` | verified | 2026-12-26 |
| WikiWebHelp | 工业控制 | `app="WikiWebHelp"` | verified | 2026-12-26 |
| Hollysys-LK-Series | 工业控制 | `app="Hollysys-LK-Series"` | verified | 2026-12-26 |
| Mitsubishi-Q-Series | 工业控制 | `app="Mitsubishi-Q-Series"` | verified | 2026-12-26 |
| WorkPlace-Systems-Plc | 工业控制 | `app="WorkPlace-Systems-Plc"` | verified | 2026-12-26 |
| PHOENIX_CONTACT-ILC-191-ETH | 工业控制 | `app="PHOENIX_CONTACT-ILC-191-ETH"` | verified | 2026-12-26 |
| Sri-Lanka-Telecom-PLC | 工业控制 | `app="Sri-Lanka-Telecom-PLC"` | verified | 2026-12-26 |
| INDAS-WEB-SCADA | 工业控制 | `app="INDAS-WEB-SCADA"` | verified | 2026-12-26 |
| HUAWEI-ESPACE-7910 | VOIP | `app="HUAWEI-ESPACE-7910"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-IP112 | VOIP | `app="Enterprise-IP-phone-SIP-IP112"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-T18P | VOIP | `app="Enterprise-IP-phone-SIP-T18P"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-T20P | VOIP | `app="Enterprise-IP-phone-SIP-T20P"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-T22P | VOIP | `app="Enterprise-IP-phone-SIP-T22P"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-T26P | VOIP | `app="Enterprise-IP-phone-SIP-T26P"` | verified | 2026-12-26 |
| Enterprise-IP-phone-SIP-T28P | VOIP | `app="Enterprise-IP-phone-SIP-T28P"` | verified | 2026-12-26 |
| FORTINET-FG1000C | 防火墙 | `app="FORTINET-FG1000C"` | verified | 2026-12-26 |
| FORTINET-FG100A | 防火墙 | `app="FORTINET-FG100A"` | verified | 2026-12-26 |
| FORTINET-FG100D | 防火墙 | `app="FORTINET-FG100D"` | verified | 2026-12-26 |
| FORTINET-FG100D_WTC | 防火墙 | `app="FORTINET-FG100D_WTC"` | verified | 2026-12-26 |
| FORTINET-FG200B | 防火墙 | `app="FORTINET-FG200B"` | verified | 2026-12-26 |
| FORTINET-FG240D | 防火墙 | `app="FORTINET-FG240D"` | verified | 2026-12-26 |
| FORTINET-fg300d | 防火墙 | `app="FORTINET-fg300d"` | verified | 2026-12-26 |
| FORTINET-FGT-300 | 防火墙 | `app="FORTINET-FGT-300"` | verified | 2026-12-26 |
| Firefox-Spdy | 网站模块 | `app="Firefox-Spdy"` | verified | 2026-12-26 |
| mod_antiloris | 网站模块 | `app="mod_antiloris"` | verified | 2026-12-26 |
| mod_auth_kerb | 网站模块 | `app="mod_auth_kerb"` | verified | 2026-12-26 |
| mod_auth_pam | 网站模块 | `app="mod_auth_pam"` | verified | 2026-12-26 |
| mod_auth_passthrough | 网站模块 | `app="mod_auth_passthrough"` | verified | 2026-12-26 |
| mod_autoindex_color | 网站模块 | `app="mod_autoindex_color"` | verified | 2026-12-26 |
| mod_encoding | 网站模块 | `app="mod_encoding"` | verified | 2026-12-26 |
| Ericsson-DBC42202电话机 | 其他网络产品 | `app="Ericsson-DBC42202电话机"` | verified | 2026-12-26 |
| AVAYA-Phone | 其他网络产品 | `app="AVAYA-Phone"` | verified | 2026-12-26 |
| CASA-C3000 | 其他网络产品 | `app="CASA-C3000"` | verified | 2026-12-26 |
| CASA-C3200 | 其他网络产品 | `app="CASA-C3200"` | verified | 2026-12-26 |
| CISCO-D9032 | 其他网络产品 | `app="CISCO-D9032"` | verified | 2026-12-26 |
| CISCO-D9600 | 其他网络产品 | `app="CISCO-D9600"` | verified | 2026-12-26 |
| CISCO-D9854 | 其他网络产品 | `app="CISCO-D9854"` | verified | 2026-12-26 |
| D_Link-DWL-1000AP+ | 移动或商业热点 | `app="D_Link-DWL-1000AP+"` | verified | 2026-12-26 |
| D_Link-DWL-2000AP+ | 移动或商业热点 | `app="D_Link-DWL-2000AP+"` | verified | 2026-12-26 |
| D_Link-DWL-2000AP+A | 移动或商业热点 | `app="D_Link-DWL-2000AP+A"` | verified | 2026-12-26 |
| D_Link-DWL-2100AP | 移动或商业热点 | `app="D_Link-DWL-2100AP"` | verified | 2026-12-26 |
| D_Link-DWL-3200AP | 移动或商业热点 | `app="D_Link-DWL-3200AP"` | verified | 2026-12-26 |
| D_Link-DWL-7100AP | 移动或商业热点 | `app="D_Link-DWL-7100AP"` | verified | 2026-12-26 |
| D_Link-DWL-900AP+ | 移动或商业热点 | `app="D_Link-DWL-900AP+"` | verified | 2026-12-26 |
| armv5teb平台 | 物联网行业 | `app="armv5teb平台"` | verified | 2026-12-26 |
| armv5tejb平台 | 物联网行业 | `app="armv5tejb平台"` | verified | 2026-12-26 |
| armv6l平台 | 物联网行业 | `app="armv6l平台"` | verified | 2026-12-26 |
| armv7l平台 | 物联网行业 | `app="armv7l平台"` | verified | 2026-12-26 |
| IOTSOFTVN | 物联网行业 | `app="IOTSOFTVN"` | verified | 2026-12-26 |
| EControl | 物联网行业 | `app="EControl"` | verified | 2026-12-26 |
| AA-IOT-Server | 物联网行业 | `app="AA-IOT-Server"` | verified | 2026-12-26 |
| PHP/3.0.18-pre | 脚本语言 | `app="PHP/3.0.18-pre"` | verified | 2026-12-26 |
| PHP/5.2.12-with-Suhosin-Patch | 脚本语言 | `app="PHP/5.2.12-with-Suhosin-Patch"` | verified | 2026-12-26 |
| PHP/5.2.17-with-Suhosin-Patch | 脚本语言 | `app="PHP/5.2.17-with-Suhosin-Patch"` | verified | 2026-12-26 |
| php/5.5.0 | 脚本语言 | `app="php/5.5.0"` | verified | 2026-12-26 |
| php/5.5.5 | 脚本语言 | `app="php/5.5.5"` | verified | 2026-12-26 |
| PHP/5.6.31 | 脚本语言 | `app="PHP/5.6.31"` | verified | 2026-12-26 |
| PHP/7.0.11 | 脚本语言 | `app="PHP/7.0.11"` | verified | 2026-12-26 |
| PHP/7.0.24 | 脚本语言 | `app="PHP/7.0.24"` | verified | 2026-12-26 |
| GREYHOUND-RPC-Server | Web中间件 | `app="GREYHOUND-RPC-Server"` | verified | 2026-12-26 |
| citrix-NetScaler-NS10.5:-Build-56.22.nc | Web中间件 | `app="citrix-NetScaler-NS10.5:-Build-56.22.nc"` | verified | 2026-12-26 |
| citrix-NetScaler-NS11.1:-Build-52.13.nc | Web中间件 | `app="citrix-NetScaler-NS11.1:-Build-52.13.nc"` | verified | 2026-12-26 |
| citrix-NetScaler-NS11.0:-Build-65.31.nc | Web中间件 | `app="citrix-NetScaler-NS11.0:-Build-65.31.nc"` | verified | 2026-12-26 |
| citrix-NetScaler-NS11.0:-Build-62.10.nc | Web中间件 | `app="citrix-NetScaler-NS11.0:-Build-62.10.nc"` | verified | 2026-12-26 |
| citrix-NetScaler-NS10.5:-Build-52.11.nc | Web中间件 | `app="citrix-NetScaler-NS10.5:-Build-52.11.nc"` | verified | 2026-12-26 |
| citrix-NetScaler-NS11.0:-Build-65.35.nc | Web中间件 | `app="citrix-NetScaler-NS11.0:-Build-65.35.nc"` | verified | 2026-12-26 |
| Worldgroup-Server | 应用服务器 | `app="Worldgroup-Server"` | verified | 2026-12-26 |
| InforSuite | 应用服务器 | `app="InforSuite"` | verified | 2026-12-26 |
| SEH-myUTN-80 | 应用服务器 | `app="SEH-myUTN-80"` | verified | 2026-12-26 |
| SEH-myUTN-800 | 应用服务器 | `app="SEH-myUTN-800"` | verified | 2026-12-26 |
| WendzelNNTPd | 应用服务器 | `app="WendzelNNTPd"` | verified | 2026-12-26 |
| colobus-NNTP服务器 | 应用服务器 | `app="colobus-NNTP服务器"` | verified | 2026-12-26 |
| KEMP-Tech-LoadMaster | 应用服务器 | `app="KEMP-Tech-LoadMaster"` | verified | 2026-12-26 |
| Ericom-AccessNow-Server | 应用服务器 | `app="Ericom-AccessNow-Server"` | verified | 2026-12-26 |
| 9212-POWER-Control | 服务器模块 | `app="9212-POWER-Control"` | verified | 2026-12-26 |
| 9258-POWER-Control | 服务器模块 | `app="9258-POWER-Control"` | verified | 2026-12-26 |
| 9280-POWER-Control | 服务器模块 | `app="9280-POWER-Control"` | verified | 2026-12-26 |
| brother-NC-03w | 服务器模块 | `app="brother-NC-03w"` | verified | 2026-12-26 |
| brother-NC-04h | 服务器模块 | `app="brother-NC-04h"` | verified | 2026-12-26 |
| brother-NC-110h | 服务器模块 | `app="brother-NC-110h"` | verified | 2026-12-26 |
| brother-NC-120w | 服务器模块 | `app="brother-NC-120w"` | verified | 2026-12-26 |
| 希尔OA | OA系统 | `app="希尔OA"` | verified | 2026-12-26 |
| 山大鲁能-OA | OA系统 | `app="山大鲁能-OA"` | verified | 2026-12-26 |
| LemonOA | OA系统 | `app="LemonOA"` | verified | 2026-12-26 |
| 东南股份智能办公系统 | OA系统 | `app="东南股份智能办公系统"` | verified | 2026-12-26 |
| 中原粮库无纸化办公系统 | OA系统 | `app="中原粮库无纸化办公系统"` | verified | 2026-12-26 |
| 倍斯特无纸化办公系统 | OA系统 | `app="倍斯特无纸化办公系统"` | verified | 2026-12-26 |
| 和田燃气网络智能办公系统 | OA系统 | `app="和田燃气网络智能办公系统"` | verified | 2026-12-26 |
| 0376智能办公系统 | OA系统 | `app="0376智能办公系统"` | verified | 2026-12-26 |
| 2017版鲁检公司智能办公系统 | OA系统 | `app="2017版鲁检公司智能办公系统"` | verified | 2026-12-26 |
| 21CCNN智能OA办公系统 | OA系统 | `app="21CCNN智能OA办公系统"` | verified | 2026-12-26 |
| CISCO-EOS-MX70 | 其他安全产品 | `app="CISCO-EOS-MX70"` | verified | 2026-12-26 |
| blackstratus_log_storm | 其他安全产品 | `app="blackstratus_log_storm"` | verified | 2026-12-26 |
| Anmeldung-am-Mailarchiv-Gateway.-Bitte-geben-Sie-Benutzername-und-Passwort-ein. | 其他安全产品 | `app="Anmeldung-am-Mailarchiv-Gateway.-Bitte-geben-Sie-Benutzername-und-Passwort-ein."` | verified | 2026-12-26 |
| AT&T-Vyatta | 其他安全产品 | `app="AT&T-Vyatta"` | verified | 2026-12-26 |
| CBS-SecureComputing/SG300 | 其他安全产品 | `app="CBS-SecureComputing/SG300"` | verified | 2026-12-26 |
| CISCO-ISA550 | 其他安全产品 | `app="CISCO-ISA550"` | verified | 2026-12-26 |
| CISCO-ISA570 | 其他安全产品 | `app="CISCO-ISA570"` | verified | 2026-12-26 |
| HUAWEI-AC6605 | 服务器管理 | `app="HUAWEI-AC6605"` | verified | 2026-12-26 |
| 倍网咨询-SG4005 | 服务器管理 | `app="倍网咨询-SG4005"` | verified | 2026-12-26 |
| Schneider-APC-AP7900 | 服务器管理 | `app="Schneider-APC-AP7900"` | verified | 2026-12-26 |
| Schneider-APC-AP7901 | 服务器管理 | `app="Schneider-APC-AP7901"` | verified | 2026-12-26 |
| Schneider-APC-AP7902 | 服务器管理 | `app="Schneider-APC-AP7902"` | verified | 2026-12-26 |
| Schneider-APC-AP7911 | 服务器管理 | `app="Schneider-APC-AP7911"` | verified | 2026-12-26 |
| Schneider-APC-AP7920 | 服务器管理 | `app="Schneider-APC-AP7920"` | verified | 2026-12-26 |
| Schneider-APC-AP7921 | 服务器管理 | `app="Schneider-APC-AP7921"` | verified | 2026-12-26 |
| DCH-5200P | 媒体设备 | `app="DCH-5200P"` | verified | 2026-12-26 |
| Digigram-PYKO | 媒体设备 | `app="Digigram-PYKO"` | verified | 2026-12-26 |
| Access-流媒体服务器 | 媒体设备 | `app="Access-流媒体服务器"` | verified | 2026-12-26 |
| KERBL-1084 | 媒体设备 | `app="KERBL-1084"` | verified | 2026-12-26 |
| AmaxDigitec-AIP205 | 媒体设备 | `app="AmaxDigitec-AIP205"` | verified | 2026-12-26 |
| AmaxDigitec-AIW106 | 媒体设备 | `app="AmaxDigitec-AIW106"` | verified | 2026-12-26 |
| AmaxDigitec-AIW207 | 媒体设备 | `app="AmaxDigitec-AIW207"` | verified | 2026-12-26 |
| 教育教学监测与保障软件 | 教育行业 | `app="教育教学监测与保障软件"` | verified | 2026-12-26 |
| 2018年陕西成人高等学历院校及专业查询系统 | 教育行业 | `app="2018年陕西成人高等学历院校及专业查询系统"` | verified | 2026-12-26 |
| 2019年秋季入学报名及录取情况查询系统 | 教育行业 | `app="2019年秋季入学报名及录取情况查询系统"` | verified | 2026-12-26 |
| andisk-在线培训系统 | 教育行业 | `app="andisk-在线培训系统"` | verified | 2026-12-26 |
| APMS-全通纸笔王网上阅卷系统 | 教育行业 | `app="APMS-全通纸笔王网上阅卷系统"` | verified | 2026-12-26 |
| 中外合作办学项目申报系统 | 教育行业 | `app="中外合作办学项目申报系统"` | verified | 2026-12-26 |
| 安全培训模拟考试系统后台管理 | 教育行业 | `app="安全培训模拟考试系统后台管理"` | verified | 2026-12-26 |
| FUJITSU-TPS5-Cloud | 企业云平台 | `app="FUJITSU-TPS5-Cloud"` | verified | 2026-12-26 |
| Brady-Link360 | 企业云平台 | `app="Brady-Link360"` | verified | 2026-12-26 |
| CgWeb-CgWeb-Software | 企业云平台 | `app="CgWeb-CgWeb-Software"` | verified | 2026-12-26 |
| MuleSoft-CloudHub-iPaaS | 企业云平台 | `app="MuleSoft-CloudHub-iPaaS"` | verified | 2026-12-26 |
| DGLogik-DGLux | 企业云平台 | `app="DGLogik-DGLux"` | verified | 2026-12-26 |
| Teradici-WebApp-Server | 企业云平台 | `app="Teradici-WebApp-Server"` | verified | 2026-12-26 |
| MB-connect-line-mbCONNECT24 | 企业云平台 | `app="MB-connect-line-mbCONNECT24"` | verified | 2026-12-26 |
| Mediastream-Mediastream-Platform | 企业云平台 | `app="Mediastream-Mediastream-Platform"` | verified | 2026-12-26 |
| Qualys-Cloud-Platform | 企业云平台 | `app="Qualys-Cloud-Platform"` | verified | 2026-12-26 |
| ZAM-Apps-ZamApps | CRM | `app="ZAM-Apps-ZamApps"` | verified | 2026-12-26 |
| DealerPeak-Automotive-CRM | CRM | `app="DealerPeak-Automotive-CRM"` | verified | 2026-12-26 |
| Cheetah-CRM-Login | CRM | `app="Cheetah-CRM-Login"` | verified | 2026-12-26 |
| Disability-Benefits-Plus-CRM-Login | CRM | `app="Disability-Benefits-Plus-CRM-Login"` | verified | 2026-12-26 |
| Easy-CRM-Login | CRM | `app="Easy-CRM-Login"` | verified | 2026-12-26 |
| EZ-CRM-–-EZ-Energy-Services-Login | CRM | `app="EZ-CRM-–-EZ-Energy-Services-Login"` | verified | 2026-12-26 |
| Ferius-CRM-Login | CRM | `app="Ferius-CRM-Login"` | verified | 2026-12-26 |
| TrangoLINK-Apex | 网络模块 | `app="TrangoLINK-Apex"` | verified | 2026-12-26 |
| TrangoLINK-ApexPlus | 网络模块 | `app="TrangoLINK-ApexPlus"` | verified | 2026-12-26 |
| TrangoLINK-GigaPlus | 网络模块 | `app="TrangoLINK-GigaPlus"` | verified | 2026-12-26 |
| zoomtech-Access | 网络模块 | `app="zoomtech-Access"` | verified | 2026-12-26 |
| MOXA-NE-4110S | 网络模块 | `app="MOXA-NE-4110S"` | verified | 2026-12-26 |
| MOXA-E1211 | 网络模块 | `app="MOXA-E1211"` | verified | 2026-12-26 |
| MOXA-E1212 | 网络模块 | `app="MOXA-E1212"` | verified | 2026-12-26 |
| Posterita-POS | ERP | `app="Posterita-POS"` | verified | 2026-12-26 |
| DroidForge-ERP-Login | ERP | `app="DroidForge-ERP-Login"` | verified | 2026-12-26 |
| Ewatchfactory-ERP-Access-Login | ERP | `app="Ewatchfactory-ERP-Access-Login"` | verified | 2026-12-26 |
| GreenPro-ERP-Login | ERP | `app="GreenPro-ERP-Login"` | verified | 2026-12-26 |
| INNEXIV-ERP-Login | ERP | `app="INNEXIV-ERP-Login"` | verified | 2026-12-26 |
| ISI-ERP-Login-ISI-ERP | ERP | `app="ISI-ERP-Login-ISI-ERP"` | verified | 2026-12-26 |
| Little-ERP-Login | ERP | `app="Little-ERP-Login"` | verified | 2026-12-26 |
| DBR-T550 | DVR | `app="DBR-T550"` | verified | 2026-12-26 |
| DBR-T660 | DVR | `app="DBR-T660"` | verified | 2026-12-26 |
| DBR-Z150 | DVR | `app="DBR-Z150"` | verified | 2026-12-26 |
| DBR-Z160 | DVR | `app="DBR-Z160"` | verified | 2026-12-26 |
| DBR-Z310 | DVR | `app="DBR-Z310"` | verified | 2026-12-26 |
| DBR-Z410 | DVR | `app="DBR-Z410"` | verified | 2026-12-26 |
| DBR-Z420 | DVR | `app="DBR-Z420"` | verified | 2026-12-26 |
| snorby | 监控系统 | `app="snorby"` | verified | 2026-12-26 |
| Schneider-NetBotz-RackBotz-310C | 监控系统 | `app="Schneider-NetBotz-RackBotz-310C"` | verified | 2026-12-26 |
| Schneider-NetBotz-RackBotz-310E | 监控系统 | `app="Schneider-NetBotz-RackBotz-310E"` | verified | 2026-12-26 |
| Schneider-NetBotz-WallBotz-300 | 监控系统 | `app="Schneider-NetBotz-WallBotz-300"` | verified | 2026-12-26 |
| Schneider-NetBotz-WallBotz-310 | 监控系统 | `app="Schneider-NetBotz-WallBotz-310"` | verified | 2026-12-26 |
| Schneider-NetBotz-WallBotz-310C | 监控系统 | `app="Schneider-NetBotz-WallBotz-310C"` | verified | 2026-12-26 |
| Schneider-NetBotz-WallBotz-400 | 监控系统 | `app="Schneider-NetBotz-WallBotz-400"` | verified | 2026-12-26 |
| Schneider-NetBotz-WallBotz-400C | 监控系统 | `app="Schneider-NetBotz-WallBotz-400C"` | verified | 2026-12-26 |
| AXIS-Monitor-Application | 监控系统 | `app="AXIS-Monitor-Application"` | verified | 2026-12-26 |
| Asentria-SiteBoss-350 | 监控系统 | `app="Asentria-SiteBoss-350"` | verified | 2026-12-26 |
| HIKVISION-iVMS-7700-可视化综合管理应用平台 | 视频管理产品 | `app="HIKVISION-iVMS-7700-可视化综合管理应用平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-7800-可视化综合管理应用平台 | 视频管理产品 | `app="HIKVISION-iVMS-7800-可视化综合管理应用平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-7900城市消防可视化报警联网平台 | 视频管理产品 | `app="HIKVISION-iVMS-7900城市消防可视化报警联网平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-7XX0-可视化综合管理应用平台 | 视频管理产品 | `app="HIKVISION-iVMS-7XX0-可视化综合管理应用平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-8300-A-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-8300-A-安防集成平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-8300-B-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-8300-B-安防集成平台"` | verified | 2026-12-26 |
| HIKVISION-iVMS-83X0E-安防集成平台 | 视频管理产品 | `app="HIKVISION-iVMS-83X0E-安防集成平台"` | verified | 2026-12-26 |
| HUAWEI-SmartAX-MT882u | Modem | `app="HUAWEI-SmartAX-MT882u"` | verified | 2026-12-26 |
| HUAWEI-SmartAX-MT882r-T-ADSL-Router | Modem | `app="HUAWEI-SmartAX-MT882r-T-ADSL-Router"` | verified | 2026-12-26 |
| Cybertec-Series-2155 | Modem | `app="Cybertec-Series-2155"` | verified | 2026-12-26 |
| Cybertec-Series-2255 | Modem | `app="Cybertec-Series-2255"` | verified | 2026-12-26 |
| Cybertec-Series-2455 | Modem | `app="Cybertec-Series-2455"` | verified | 2026-12-26 |
| Cybertec-Series-5000 | Modem | `app="Cybertec-Series-5000"` | verified | 2026-12-26 |
| Cybertec-Series-5350 | Modem | `app="Cybertec-Series-5350"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST-000177 | NAS | `app="Raidweb-Maxtronic-Orion-410ST-000177"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST-140199 | NAS | `app="Raidweb-Maxtronic-Orion-410ST-140199"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST-140123 | NAS | `app="Raidweb-Maxtronic-Orion-410ST-140123"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST-000077 | NAS | `app="Raidweb-Maxtronic-Orion-410ST-000077"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410ST-000043 | NAS | `app="Raidweb-Maxtronic-Orion-410ST-000043"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410SR-141373 | NAS | `app="Raidweb-Maxtronic-Orion-410SR-141373"` | verified | 2026-12-26 |
| Raidweb-Maxtronic-Orion-410SR | NAS | `app="Raidweb-Maxtronic-Orion-410SR"` | verified | 2026-12-26 |
| Ixaya-Project-Management-login-Ixaya-Project-Management | 项目管理 | `app="Ixaya-Project-Management-login-Ixaya-Project-Management"` | verified | 2026-12-26 |
| Aqua-knowledge-Project-Management | 项目管理 | `app="Aqua-knowledge-Project-Management"` | verified | 2026-12-26 |
| Asurit-Project-Management | 项目管理 | `app="Asurit-Project-Management"` | verified | 2026-12-26 |
| Bookkeeping360-Project-Management | 项目管理 | `app="Bookkeeping360-Project-Management"` | verified | 2026-12-26 |
| BStar-Project-Management | 项目管理 | `app="BStar-Project-Management"` | verified | 2026-12-26 |
| bulgarconsult-PROJECT-MANAGEMENT | 项目管理 | `app="bulgarconsult-PROJECT-MANAGEMENT"` | verified | 2026-12-26 |
| CBS-Project-Management | 项目管理 | `app="CBS-Project-Management"` | verified | 2026-12-26 |
| CHP-Software-Project-Management | 项目管理 | `app="CHP-Software-Project-Management"` | verified | 2026-12-26 |
| Assurances | 医疗行业 | `app="Assurances"` | verified | 2026-12-26 |
| 倍优-在线视功能检测与治疗系统 | 医疗行业 | `app="倍优-在线视功能检测与治疗系统"` | verified | 2026-12-26 |
| CharruaSoft-Vistabox | 医疗行业 | `app="CharruaSoft-Vistabox"` | verified | 2026-12-26 |
| 114USA网上预约挂号系统 | 医疗行业 | `app="114USA网上预约挂号系统"` | verified | 2026-12-26 |
| 赣西医院体检报告查询系统 | 医疗行业 | `app="赣西医院体检报告查询系统"` | verified | 2026-12-26 |
| 体检中心体检查询系统 | 医疗行业 | `app="体检中心体检查询系统"` | verified | 2026-12-26 |
| 健康体检中心报告查询系统 | 医疗行业 | `app="健康体检中心报告查询系统"` | verified | 2026-12-26 |
| Trustwave-Secure-Web-Gateway(TW-SWG) | 安全网关 | `app="Trustwave-Secure-Web-Gateway(TW-SWG)"` | verified | 2026-12-26 |
| CISCO-HFC-Network-Monitoring-Gateway | 安全网关 | `app="CISCO-HFC-Network-Monitoring-Gateway"` | verified | 2026-12-26 |
| PIOLINK-Application-Switch-10020 | 安全网关 | `app="PIOLINK-Application-Switch-10020"` | verified | 2026-12-26 |
| PIOLINK-Application-Switch-3716 | 安全网关 | `app="PIOLINK-Application-Switch-3716"` | verified | 2026-12-26 |
| PIOLINK-Application-Switch-4500 | 安全网关 | `app="PIOLINK-Application-Switch-4500"` | verified | 2026-12-26 |
| PIOLINK-Application-Switch-5016 | 安全网关 | `app="PIOLINK-Application-Switch-5016"` | verified | 2026-12-26 |
| PIOLINK-Application-Switch-K4224 | 安全网关 | `app="PIOLINK-Application-Switch-K4224"` | verified | 2026-12-26 |
| Taurus-Server-Appliance | 硬件服务器 | `app="Taurus-Server-Appliance"` | verified | 2026-12-26 |
| Atop-SE5001A-21 | 硬件服务器 | `app="Atop-SE5001A-21"` | verified | 2026-12-26 |
| Oracle-SUN-FIRE-X2270 | 硬件服务器 | `app="Oracle-SUN-FIRE-X2270"` | verified | 2026-12-26 |
| Oracle-SUN-FIRE-X4140 | 硬件服务器 | `app="Oracle-SUN-FIRE-X4140"` | verified | 2026-12-26 |
| Oracle-SUN-FIRE-X4150 | 硬件服务器 | `app="Oracle-SUN-FIRE-X4150"` | verified | 2026-12-26 |
| Oracle-SUN-FIRE-X4170 | 硬件服务器 | `app="Oracle-SUN-FIRE-X4170"` | verified | 2026-12-26 |
| Oracle-SUN-FIRE-X4250 | 硬件服务器 | `app="Oracle-SUN-FIRE-X4250"` | verified | 2026-12-26 |
| Xataface | 开发框架 | `app="Xataface"` | verified | 2026-12-26 |
| goji | 开发框架 | `app="goji"` | verified | 2026-12-26 |
| partial.js | 开发框架 | `app="partial.js"` | verified | 2026-12-26 |
| Silex-Application | 开发框架 | `app="Silex-Application"` | verified | 2026-12-26 |
| Smarty | 开发框架 | `app="Smarty"` | verified | 2026-12-26 |
| web.go | 开发框架 | `app="web.go"` | verified | 2026-12-26 |
| MICRO_FOCUS-VisiBroker | 开发框架 | `app="MICRO_FOCUS-VisiBroker"` | verified | 2026-12-26 |
| BeeHive | 开发框架 | `app="BeeHive"` | verified | 2026-12-26 |
| Goliath | 开发框架 | `app="Goliath"` | verified | 2026-12-26 |
| Perl-Dancer | 开发框架 | `app="Perl-Dancer"` | verified | 2026-12-26 |
| Sony-LocationFree-TV | 串口服务器 | `app="Sony-LocationFree-TV"` | verified | 2026-12-26 |
| GW51C-MAXI-WD | 串口服务器 | `app="GW51C-MAXI-WD"` | verified | 2026-12-26 |
| MOXA/UC-7110 | 串口服务器 | `app="MOXA/UC-7110"` | verified | 2026-12-26 |
| MOXA/UC7110 | 串口服务器 | `app="MOXA/UC7110"` | verified | 2026-12-26 |
| MOXA/UC7112 | 串口服务器 | `app="MOXA/UC7112"` | verified | 2026-12-26 |
| MOXA-NP-BBRsx | 串口服务器 | `app="MOXA-NP-BBRsx"` | verified | 2026-12-26 |
| MOXA-NP1250_QOS_SWITCH | 串口服务器 | `app="MOXA-NP1250_QOS_SWITCH"` | verified | 2026-12-26 |
| 1st-SMTP-Server | 邮件服务器 | `app="1st-SMTP-Server"` | verified | 2026-12-26 |
| Qmail-Toaster | 邮件服务器 | `app="Qmail-Toaster"` | verified | 2026-12-26 |
| Everywow-zxMailServer | 邮件服务器 | `app="Everywow-zxMailServer"` | verified | 2026-12-26 |
| Ventia-Pty-DeskNow | 邮件服务器 | `app="Ventia-Pty-DeskNow"` | verified | 2026-12-26 |
| DEEPsoft-Postian | 邮件服务器 | `app="DEEPsoft-Postian"` | verified | 2026-12-26 |
| ArGoSoft-Mail-Server-Freeware | 邮件服务器 | `app="ArGoSoft-Mail-Server-Freeware"` | verified | 2026-12-26 |
| SpaceMail-Custom-Web-Server-1.0 | 邮件服务器 | `app="SpaceMail-Custom-Web-Server-1.0"` | verified | 2026-12-26 |
| Sony-PCS-G60-Web-Control | 视频会议 | `app="Sony-PCS-G60-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-G70-Web-Control | 视频会议 | `app="Sony-PCS-G70-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-TL30-Web-Control | 视频会议 | `app="Sony-PCS-TL30-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-TL33-Web-Control | 视频会议 | `app="Sony-PCS-TL33-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-TL50-Web-Control | 视频会议 | `app="Sony-PCS-TL50-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-XG80/55-Web-Control | 视频会议 | `app="Sony-PCS-XG80/55-Web-Control"` | verified | 2026-12-26 |
| Sony-PCS-XL55-Web-Control | 视频会议 | `app="Sony-PCS-XL55-Web-Control"` | verified | 2026-12-26 |
| KONICA_MINOLTA-FTP | FTP服务器 | `app="KONICA_MINOLTA-FTP"` | verified | 2026-12-26 |
| Lexmark-FTP | FTP服务器 | `app="Lexmark-FTP"` | verified | 2026-12-26 |
| Dumb-FTP-Server | FTP服务器 | `app="Dumb-FTP-Server"` | verified | 2026-12-26 |
| Dumbster-fake-smtpd | FTP服务器 | `app="Dumbster-fake-smtpd"` | verified | 2026-12-26 |
| Pablo-Baby-FTP | FTP服务器 | `app="Pablo-Baby-FTP"` | verified | 2026-12-26 |
| BisonWare-BisonFTP | FTP服务器 | `app="BisonWare-BisonFTP"` | verified | 2026-12-26 |
| Acritum-Femitter | FTP服务器 | `app="Acritum-Femitter"` | verified | 2026-12-26 |
| 1:N人脸识别考勤系统 | HR系统 | `app="1:N人脸识别考勤系统"` | verified | 2026-12-26 |
| 全球异地连锁远程网络云考勤门禁系统 | HR系统 | `app="全球异地连锁远程网络云考勤门禁系统"` | verified | 2026-12-26 |
| AAM-\|-实时智能考勤系统 | HR系统 | `app="AAM-\|-实时智能考勤系统"` | verified | 2026-12-26 |
| 云粒智慧内部招聘系统 | HR系统 | `app="云粒智慧内部招聘系统"` | verified | 2026-12-26 |
| Approach-HRMS | HR系统 | `app="Approach-HRMS"` | verified | 2026-12-26 |
| C&A考勤系统（WTS）-门店及PT | HR系统 | `app="C&A考勤系统（WTS）-门店及PT"` | verified | 2026-12-26 |
| WPDC人力资源系统 | HR系统 | `app="WPDC人力资源系统"` | verified | 2026-12-26 |
| AlphaSSL-CA-SHA256-G2 | SSL证书 | `app="AlphaSSL-CA-SHA256-G2"` | verified | 2026-12-26 |
| TrustAsia-TLS-RSA-CA-G8 | SSL证书 | `app="TrustAsia-TLS-RSA-CA-G8"` | verified | 2026-12-26 |
| iDRAC7-default-certificate | SSL证书 | `app="iDRAC7-default-certificate"` | verified | 2026-12-26 |
| WoTrus-OV-SSL-Pro-CA | SSL证书 | `app="WoTrus-OV-SSL-Pro-CA"` | verified | 2026-12-26 |
| Thawte-CN-RSA-CA-G1 | SSL证书 | `app="Thawte-CN-RSA-CA-G1"` | verified | 2026-12-26 |
| GeoTrust-EV-CN-RSA-G1 | SSL证书 | `app="GeoTrust-EV-CN-RSA-G1"` | verified | 2026-12-26 |
| HUAWEI-IT-Product-CA | SSL证书 | `app="HUAWEI-IT-Product-CA"` | verified | 2026-12-26 |
| Galaxy-Note-5-(SM-G955N) | 其他终端 | `app="Galaxy-Note-5-(SM-G955N)"` | verified | 2026-12-26 |
| Galaxy-Note-5-(SM-N920K) | 其他终端 | `app="Galaxy-Note-5-(SM-N920K)"` | verified | 2026-12-26 |
| Galaxy-S6-Edge+-(SM-G928L) | 其他终端 | `app="Galaxy-S6-Edge+-(SM-G928L)"` | verified | 2026-12-26 |
| Galaxy-S8-(SM-G950N) | 其他终端 | `app="Galaxy-S8-(SM-G950N)"` | verified | 2026-12-26 |
| Galaxy-S8-Plus-(SM-G955N) | 其他终端 | `app="Galaxy-S8-Plus-(SM-G955N)"` | verified | 2026-12-26 |
| Galaxy-Note-5-(SM-N920L) | 其他终端 | `app="Galaxy-Note-5-(SM-N920L)"` | verified | 2026-12-26 |
| Galaxy-Note-5-(SM-N920S) | 其他终端 | `app="Galaxy-Note-5-(SM-N920S)"` | verified | 2026-12-26 |
| Xen-Linux-xen-10-2.6.32.43 | 虚拟化 | `app="Xen-Linux-xen-10-2.6.32.43"` | verified | 2026-12-26 |
| Xen-Linux-xen-226-3.10.0+10 | 虚拟化 | `app="Xen-Linux-xen-226-3.10.0+10"` | verified | 2026-12-26 |
| Xen-Linux-XEN-3.2.0-4 | 虚拟化 | `app="Xen-Linux-XEN-3.2.0-4"` | verified | 2026-12-26 |
| Xen-Linux-xen00-3.11.0 | 虚拟化 | `app="Xen-Linux-xen00-3.11.0"` | verified | 2026-12-26 |
| Xen-Linux-xen01-3.10.0+10 | 虚拟化 | `app="Xen-Linux-xen01-3.10.0+10"` | verified | 2026-12-26 |
| Xen-Linux-xen114-2.6.32.43 | 虚拟化 | `app="Xen-Linux-xen114-2.6.32.43"` | verified | 2026-12-26 |
| Xen-Linux-xen159-137-2.6.32 | 虚拟化 | `app="Xen-Linux-xen159-137-2.6.32"` | verified | 2026-12-26 |
| 中国轻工业经济运行及预测预警系统 | 工业互联网行业 | `app="中国轻工业经济运行及预测预警系统"` | verified | 2026-12-26 |
| 仁寿自来水工业表远程控制系统V2.0 | 工业互联网行业 | `app="仁寿自来水工业表远程控制系统V2.0"` | verified | 2026-12-26 |
| 一呼百应-“互联网+制造”工业互联平台 | 工业互联网行业 | `app="一呼百应-“互联网+制造”工业互联平台"` | verified | 2026-12-26 |
| 九仓数-\|-大数据分析，工业物联网 | 工业互联网行业 | `app="九仓数-\|-大数据分析，工业物联网"` | verified | 2026-12-26 |
| 伊之密工业互联网平台 | 工业互联网行业 | `app="伊之密工业互联网平台"` | verified | 2026-12-26 |
| 优蚂MRO工业品自营电商平台 | 工业互联网行业 | `app="优蚂MRO工业品自营电商平台"` | verified | 2026-12-26 |
| 凤凰智能设备云平台 | 工业互联网行业 | `app="凤凰智能设备云平台"` | verified | 2026-12-26 |
| nProxy-代理工具 | 代理 | `app="nProxy-代理工具"` | verified | 2026-12-26 |
| Fuze-Border-Proxy | 代理 | `app="Fuze-Border-Proxy"` | verified | 2026-12-26 |
| Neotel-Switchboard-Edge-Proxy | 代理 | `app="Neotel-Switchboard-Edge-Proxy"` | verified | 2026-12-26 |
| Ozark-Proxy | 代理 | `app="Ozark-Proxy"` | verified | 2026-12-26 |
| AnalogX-Proxy | 代理 | `app="AnalogX-Proxy"` | verified | 2026-12-26 |
| MuseGlobal-Group-MuseProxy | 代理 | `app="MuseGlobal-Group-MuseProxy"` | verified | 2026-12-26 |
| OrcaTech-Proxy | 代理 | `app="OrcaTech-Proxy"` | verified | 2026-12-26 |
| LCR-Proxy | 代理 | `app="LCR-Proxy"` | verified | 2026-12-26 |
| kangle-proxy | 代理 | `app="kangle-proxy"` | verified | 2026-12-26 |
| FileMakerPro/5.0 | 数据库管理工具 | `app="FileMakerPro/5.0"` | verified | 2026-12-26 |
| FileMakerPro/5.5Dv2-WebCompanion/5.5v3 | 数据库管理工具 | `app="FileMakerPro/5.5Dv2-WebCompanion/5.5v3"` | verified | 2026-12-26 |
| FileMakerPro/5.5Ev2-WebCompanion/5.5v3 | 数据库管理工具 | `app="FileMakerPro/5.5Ev2-WebCompanion/5.5v3"` | verified | 2026-12-26 |
| FileMakerPro/5.5Jv1 | 数据库管理工具 | `app="FileMakerPro/5.5Jv1"` | verified | 2026-12-26 |
| FileMakerPro/5.5Jv1-WebCompanion/5.5Jv4 | 数据库管理工具 | `app="FileMakerPro/5.5Jv1-WebCompanion/5.5Jv4"` | verified | 2026-12-26 |
| FileMakerPro/5.5Jv2-WebCompanion/5.5Jv3 | 数据库管理工具 | `app="FileMakerPro/5.5Jv2-WebCompanion/5.5Jv3"` | verified | 2026-12-26 |
| FileMakerPro/5.5Jv2-WebCompanion/5.5Jv4 | 数据库管理工具 | `app="FileMakerPro/5.5Jv2-WebCompanion/5.5Jv4"` | verified | 2026-12-26 |
| 6aaS运营运维系统 | 运维系统 | `app="6aaS运营运维系统"` | verified | 2026-12-26 |
| AAS-M-运维审计系统 | 运维系统 | `app="AAS-M-运维审计系统"` | verified | 2026-12-26 |
| AOS-\|-自动运维平台 | 运维系统 | `app="AOS-\|-自动运维平台"` | verified | 2026-12-26 |
| CDN运维管理系统 | 运维系统 | `app="CDN运维管理系统"` | verified | 2026-12-26 |
| FreeCDN运维管理系统 | 运维系统 | `app="FreeCDN运维管理系统"` | verified | 2026-12-26 |
| FreeCDN运维管理系统-登陆 | 运维系统 | `app="FreeCDN运维管理系统-登陆"` | verified | 2026-12-26 |
| HAC-运维审计系统 | 运维系统 | `app="HAC-运维审计系统"` | verified | 2026-12-26 |
| Lenovo-SureSAS112存储系统 | 存储系统 | `app="Lenovo-SureSAS112存储系统"` | verified | 2026-12-26 |
| HP-MSA-1040-SAN | 存储系统 | `app="HP-MSA-1040-SAN"` | verified | 2026-12-26 |
| HP-MSA-2040-SAN | 存储系统 | `app="HP-MSA-2040-SAN"` | verified | 2026-12-26 |
| HP-MSA-2040-SAS | 存储系统 | `app="HP-MSA-2040-SAS"` | verified | 2026-12-26 |
| STORAGE-00097D | 存储系统 | `app="STORAGE-00097D"` | verified | 2026-12-26 |
| STORAGE-0010 | 存储系统 | `app="STORAGE-0010"` | verified | 2026-12-26 |
| STORAGE-0014 | 存储系统 | `app="STORAGE-0014"` | verified | 2026-12-26 |
| STORAGE-0015 | 存储系统 | `app="STORAGE-0015"` | verified | 2026-12-26 |
| iScripts-MultiCart | 电商系统 | `app="iScripts-MultiCart"` | verified | 2026-12-26 |
| CactuShop | 电商系统 | `app="CactuShop"` | verified | 2026-12-26 |
| ComersusCart | 电商系统 | `app="ComersusCart"` | verified | 2026-12-26 |
| CubeCart | 电商系统 | `app="CubeCart"` | verified | 2026-12-26 |
| Escenic | 电商系统 | `app="Escenic"` | verified | 2026-12-26 |
| E-Junkie | 电商系统 | `app="E-Junkie"` | verified | 2026-12-26 |
| ICEshop | 电商系统 | `app="ICEshop"` | verified | 2026-12-26 |
| iBase4J | 大数据 | `app="iBase4J"` | verified | 2026-12-26 |
| 临床大数据分析系统 | 大数据 | `app="临床大数据分析系统"` | verified | 2026-12-26 |
| 货车检修大数据分析系统 | 大数据 | `app="货车检修大数据分析系统"` | verified | 2026-12-26 |
| ACI生意发大数据获客系统 | 大数据 | `app="ACI生意发大数据获客系统"` | verified | 2026-12-26 |
| Big-Data-Projects | 大数据 | `app="Big-Data-Projects"` | verified | 2026-12-26 |
| OKZ智能大数据彩票分析系统 | 大数据 | `app="OKZ智能大数据彩票分析系统"` | verified | 2026-12-26 |
| Stratifyd-\|-人工智能大数据分析产品 | 大数据 | `app="Stratifyd-\|-人工智能大数据分析产品"` | verified | 2026-12-26 |
| 亦庄控股产业分布大数据系统 | 大数据 | `app="亦庄控股产业分布大数据系统"` | verified | 2026-12-26 |
| 大数据威胁情报平台 | 大数据 | `app="大数据威胁情报平台"` | verified | 2026-12-26 |
| 商汤-SenseNebula-AIE | 人工智能 | `app="商汤-SenseNebula-AIE"` | verified | 2026-12-26 |
| 商汤-SenseNebula-M | 人工智能 | `app="商汤-SenseNebula-M"` | verified | 2026-12-26 |
| 云从科技-轻舟平台 | 人工智能 | `app="云从科技-轻舟平台"` | verified | 2026-12-26 |
| Perplexity-AI | 人工智能 | `app="Perplexity-AI"` | verified | 2026-12-26 |
| LLM-Chain | 人工智能 | `app="LLM-Chain"` | verified | 2026-12-26 |
| Stable-Diffusion | 人工智能 | `app="Stable-Diffusion"` | verified | 2026-12-26 |
| OpenBB-Terminal | 人工智能 | `app="OpenBB-Terminal"` | verified | 2026-12-26 |
| 10kV电缆接头安装质量管控系统 | 电力行业 | `app="10kV电缆接头安装质量管控系统"` | verified | 2026-12-26 |
| 24kw沼气发电机组 | 电力行业 | `app="24kw沼气发电机组"` | verified | 2026-12-26 |
| 康明斯柴油发电机1100千瓦 | 电力行业 | `app="康明斯柴油发电机1100千瓦"` | verified | 2026-12-26 |
| 康明斯850kw发电机组 | 电力行业 | `app="康明斯850kw发电机组"` | verified | 2026-12-26 |
| 沈阳皇姑热电SIS系统(SyncPlant-3.0) | 电力行业 | `app="沈阳皇姑热电SIS系统(SyncPlant-3.0)"` | verified | 2026-12-26 |
| 变电站监控信息智能决策及管理流程应用系统 | 电力行业 | `app="变电站监控信息智能决策及管理流程应用系统"` | verified | 2026-12-26 |
| 电力施工远程监管及调度系统 | 电力行业 | `app="电力施工远程监管及调度系统"` | verified | 2026-12-26 |
| Specialix-JETSTREAM | 打印服务器 | `app="Specialix-JETSTREAM"` | verified | 2026-12-26 |
| D_Link-DP-100+ | 打印服务器 | `app="D_Link-DP-100+"` | verified | 2026-12-26 |
| D_Link-DP-310 | 打印服务器 | `app="D_Link-DP-310"` | verified | 2026-12-26 |
| D_Link-DP-G310 | 打印服务器 | `app="D_Link-DP-G310"` | verified | 2026-12-26 |
| D_Link-DPR-1061 | 打印服务器 | `app="D_Link-DPR-1061"` | verified | 2026-12-26 |
| RICOH-FastEther8400e | 打印服务器 | `app="RICOH-FastEther8400e"` | verified | 2026-12-26 |
| SEH-Technology-TPG-25 | 打印服务器 | `app="SEH-Technology-TPG-25"` | verified | 2026-12-26 |
| 交管视频教育-beta-5.1.12 | 交通行业 | `app="交管视频教育-beta-5.1.12"` | verified | 2026-12-26 |
| 驾驶人培训与考试信息共享系统Version-3.0 | 交通行业 | `app="驾驶人培训与考试信息共享系统Version-3.0"` | verified | 2026-12-26 |
| 机动车驾驶员计时培训系统检测软件 | 交通行业 | `app="机动车驾驶员计时培训系统检测软件"` | verified | 2026-12-26 |
| 停车场进出管理系统 | 交通行业 | `app="停车场进出管理系统"` | verified | 2026-12-26 |
| 内威荣高速公路信息查询系统 | 交通行业 | `app="内威荣高速公路信息查询系统"` | verified | 2026-12-26 |
| 交管视频教育-beta-5.1.19 | 交通行业 | `app="交管视频教育-beta-5.1.19"` | verified | 2026-12-26 |
| TAK-10型客车位置追踪系统 | 交通行业 | `app="TAK-10型客车位置追踪系统"` | verified | 2026-12-26 |
| Thunderstone-Texis | 业务解决方案 | `app="Thunderstone-Texis"` | verified | 2026-12-26 |
| Nutanix-Prism | 业务解决方案 | `app="Nutanix-Prism"` | verified | 2026-12-26 |
| FortiManager-300D | 业务解决方案 | `app="FortiManager-300D"` | verified | 2026-12-26 |
| FortiManager-VM64 | 业务解决方案 | `app="FortiManager-VM64"` | verified | 2026-12-26 |
| FortiManager-200D | 业务解决方案 | `app="FortiManager-200D"` | verified | 2026-12-26 |
| Acronis-vmProtect-9.0 | 业务解决方案 | `app="Acronis-vmProtect-9.0"` | verified | 2026-12-26 |
| 科大国创-金融一体化管控系统 | 业务解决方案 | `app="科大国创-金融一体化管控系统"` | verified | 2026-12-26 |
| wordpress-qTranslate | CMS插件 | `app="wordpress-qTranslate"` | verified | 2026-12-26 |
| WP-Plugin-All-in-one-SEO-Pack | CMS插件 | `app="WP-Plugin-All-in-one-SEO-Pack"` | verified | 2026-12-26 |
| 腾讯-milu_seotool | CMS插件 | `app="腾讯-milu_seotool"` | verified | 2026-12-26 |
| uClinux-httpd | CMS插件 | `app="uClinux-httpd"` | verified | 2026-12-26 |
| Wordpress-SuperCache | CMS插件 | `app="Wordpress-SuperCache"` | verified | 2026-12-26 |
| joomla-quiz-deluxe | CMS插件 | `app="joomla-quiz-deluxe"` | verified | 2026-12-26 |
| wordpress-layerslider | CMS插件 | `app="wordpress-layerslider"` | verified | 2026-12-26 |
| jQuery | 前端库 | `app="jQuery"` | verified | 2026-12-26 |
| D3 | 前端库 | `app="D3"` | verified | 2026-12-26 |
| jQuery_UI | 前端库 | `app="jQuery_UI"` | verified | 2026-12-26 |
| YUI | 前端库 | `app="YUI"` | verified | 2026-12-26 |
| HP-rap.js | 前端库 | `app="HP-rap.js"` | verified | 2026-12-26 |
| AlloyUI | 前端库 | `app="AlloyUI"` | verified | 2026-12-26 |
| animate.css | 前端库 | `app="animate.css"` | verified | 2026-12-26 |
| React.js | 前端库 | `app="React.js"` | verified | 2026-12-26 |
| zepto.JS | 前端库 | `app="zepto.JS"` | verified | 2026-12-26 |
| Apple-Mac9,1 | 台式机 | `app="Apple-Mac9,1"` | verified | 2026-12-26 |
| Apple-Macmini5,3 | 台式机 | `app="Apple-Macmini5,3"` | verified | 2026-12-26 |
| Apple-Macmini5,2 | 台式机 | `app="Apple-Macmini5,2"` | verified | 2026-12-26 |
| Apple-Macmini5,1 | 台式机 | `app="Apple-Macmini5,1"` | verified | 2026-12-26 |
| Apple-MacPro4,1 | 台式机 | `app="Apple-MacPro4,1"` | verified | 2026-12-26 |
| Apple-iMac16,1 | 台式机 | `app="Apple-iMac16,1"` | verified | 2026-12-26 |
| Apple-iMac5,1 | 台式机 | `app="Apple-iMac5,1"` | verified | 2026-12-26 |
| Apple-MacBookPro7,1 | 台式机 | `app="Apple-MacBookPro7,1"` | verified | 2026-12-26 |
| Apple-MacPro2,1 | 台式机 | `app="Apple-MacPro2,1"` | verified | 2026-12-26 |
| SIEMENS-SIMATIC-PCS7 | 自动化控制 | `app="SIEMENS-SIMATIC-PCS7"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-ACQ | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-ACQ"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-VBB | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-VBB"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-VOQ | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-VOQ"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-ABT | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-ABT"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-ZSP | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-ZSP"` | verified | 2026-12-26 |
| Campbell_SCIENTIFIC-RCS-CR3000-VCW | 自动化控制 | `app="Campbell_SCIENTIFIC-RCS-CR3000-VCW"` | verified | 2026-12-26 |
| HUAWEI-MAS | 其他企业应用 | `app="HUAWEI-MAS"` | verified | 2026-12-26 |
| HP-Network-Automation | 其他企业应用 | `app="HP-Network-Automation"` | verified | 2026-12-26 |
| 安美互联-酒店宽带运营系统 | 其他企业应用 | `app="安美互联-酒店宽带运营系统"` | verified | 2026-12-26 |
| 岩心数字化网络发布平台及应用系统 | 其他企业应用 | `app="岩心数字化网络发布平台及应用系统"` | verified | 2026-12-26 |
| 综合地理信息系统 | 其他企业应用 | `app="综合地理信息系统"` | verified | 2026-12-26 |
| 个税系统 | 其他企业应用 | `app="个税系统"` | verified | 2026-12-26 |
| 水务对标报表管理系统 | 其他企业应用 | `app="水务对标报表管理系统"` | verified | 2026-12-26 |
| HANNA-图纸服务 | 其他企业应用 | `app="HANNA-图纸服务"` | verified | 2026-12-26 |
| ZKTECO-百傲瑞达安防管理系统平台 | 其他企业应用 | `app="ZKTECO-百傲瑞达安防管理系统平台"` | verified | 2026-12-26 |
| RedHat-Certificate-System | 其他企业应用 | `app="RedHat-Certificate-System"` | verified | 2026-12-26 |
| 元年-财务软件 | 财务系统 | `app="元年-财务软件"` | verified | 2026-12-26 |
| AcSoft | 财务系统 | `app="AcSoft"` | verified | 2026-12-26 |
| JOIN_CHEER-久其通用财表系统 | 财务系统 | `app="JOIN_CHEER-久其通用财表系统"` | verified | 2026-12-26 |
| SNB-股票交易软件 | 财务系统 | `app="SNB-股票交易软件"` | verified | 2026-12-26 |
| HostBill | 财务系统 | `app="HostBill"` | verified | 2026-12-26 |
| osTicket | 财务系统 | `app="osTicket"` | verified | 2026-12-26 |
| OTRS | 财务系统 | `app="OTRS"` | verified | 2026-12-26 |
| phpMoneyBooks | 财务系统 | `app="phpMoneyBooks"` | verified | 2026-12-26 |
| DPtech-UTM2000 | UTM | `app="DPtech-UTM2000"` | verified | 2026-12-26 |
| Hansol-NexG-VForce1406R1 | UTM | `app="Hansol-NexG-VForce1406R1"` | verified | 2026-12-26 |
| Hansol-NexG-VForce1406ZV | UTM | `app="Hansol-NexG-VForce1406ZV"` | verified | 2026-12-26 |
| Hansol-NexG-VForce1408 | UTM | `app="Hansol-NexG-VForce1408"` | verified | 2026-12-26 |
| Hansol-NexG-VForce1500 | UTM | `app="Hansol-NexG-VForce1500"` | verified | 2026-12-26 |
| Hansol-NexG-VForce2500N | UTM | `app="Hansol-NexG-VForce2500N"` | verified | 2026-12-26 |
| Hansol-NexG-VForce3500 | UTM | `app="Hansol-NexG-VForce3500"` | verified | 2026-12-26 |
| ChinaCache-CDN | CDN | `app="ChinaCache-CDN"` | verified | 2026-12-26 |
| 网宿科技-公司产品 | CDN | `app="网宿科技-公司产品"` | verified | 2026-12-26 |
| Dnion-CDN | CDN | `app="Dnion-CDN"` | verified | 2026-12-26 |
| ChinaCache-Webluker | CDN | `app="ChinaCache-Webluker"` | verified | 2026-12-26 |
| 西部数码-公司产品 | CDN | `app="西部数码-公司产品"` | verified | 2026-12-26 |
| GoCDN | CDN | `app="GoCDN"` | verified | 2026-12-26 |
| 动力在线-PowerCDN | CDN | `app="动力在线-PowerCDN"` | verified | 2026-12-26 |
| Ruijie-PowerCache内容加速系统 | CDN | `app="Ruijie-PowerCache内容加速系统"` | verified | 2026-12-26 |
| QingCloud-公司产品 | CDN | `app="QingCloud-公司产品"` | verified | 2026-12-26 |
| amazon-CloudFront | CDN | `app="amazon-CloudFront"` | verified | 2026-12-26 |
| Google-Search-Appliance | 其他服务器产品 | `app="Google-Search-Appliance"` | verified | 2026-12-26 |
| Streamline-PHP-Media-Server | 其他服务器产品 | `app="Streamline-PHP-Media-Server"` | verified | 2026-12-26 |
| biamp-Server | 其他服务器产品 | `app="biamp-Server"` | verified | 2026-12-26 |
| Tickets-CAD-System | 其他服务器产品 | `app="Tickets-CAD-System"` | verified | 2026-12-26 |
| Tiger-Netcom-Device | 其他服务器产品 | `app="Tiger-Netcom-Device"` | verified | 2026-12-26 |
| HIKVISION-备份管理服务器 | 其他服务器产品 | `app="HIKVISION-备份管理服务器"` | verified | 2026-12-26 |
| X10media-Torrent-Search-Engine | 其他服务器产品 | `app="X10media-Torrent-Search-Engine"` | verified | 2026-12-26 |
| X10media-MP3-Search-Engine | 其他服务器产品 | `app="X10media-MP3-Search-Engine"` | verified | 2026-12-26 |
| SINOSOFT-电子政务 | 政府行业 | `app="SINOSOFT-电子政务"` | verified | 2026-12-26 |
| Inspur-政务系统 | 政府行业 | `app="Inspur-政务系统"` | verified | 2026-12-26 |
| Kingdee-政务GSiS | 政府行业 | `app="Kingdee-政务GSiS"` | verified | 2026-12-26 |
| 万江港利-山洪灾害预警系统 | 政府行业 | `app="万江港利-山洪灾害预警系统"` | verified | 2026-12-26 |
| 长城-增值税发票选择确认平台 | 政府行业 | `app="长城-增值税发票选择确认平台"` | verified | 2026-12-26 |
| 共青团工作系统 | 政府行业 | `app="共青团工作系统"` | verified | 2026-12-26 |
| 综合行政执法管理系统 | 政府行业 | `app="综合行政执法管理系统"` | verified | 2026-12-26 |
| 干部培训管理系统 | 政府行业 | `app="干部培训管理系统"` | verified | 2026-12-26 |
| JOPENS-地震速报同步发布系统 | 政府行业 | `app="JOPENS-地震速报同步发布系统"` | verified | 2026-12-26 |
| 科技计划项目网上申报系统 | 政府行业 | `app="科技计划项目网上申报系统"` | verified | 2026-12-26 |
| Live800 | 客服系统 | `app="Live800"` | verified | 2026-12-26 |
| 美洽-在线客服 | 客服系统 | `app="美洽-在线客服"` | verified | 2026-12-26 |
| 云呼叫中心-客服产品 | 客服系统 | `app="云呼叫中心-客服产品"` | verified | 2026-12-26 |
| Tencent-QQ聊天 | 客服系统 | `app="Tencent-QQ聊天"` | verified | 2026-12-26 |
| Tencent-企业版QQ | 客服系统 | `app="Tencent-企业版QQ"` | verified | 2026-12-26 |
| 群英-CC客服 | 客服系统 | `app="群英-CC客服"` | verified | 2026-12-26 |
| 365webcall-公司产品 | 客服系统 | `app="365webcall-公司产品"` | verified | 2026-12-26 |
| VOS-VOS3000 | 客服系统 | `app="VOS-VOS3000"` | verified | 2026-12-26 |
| Google-Talk-Chatback | 客服系统 | `app="Google-Talk-Chatback"` | verified | 2026-12-26 |
| Hesk-产品 | 客服系统 | `app="Hesk-产品"` | verified | 2026-12-26 |
| phpBB | 论坛社区 | `app="phpBB"` | verified | 2026-12-26 |
| HDWiki | 论坛社区 | `app="HDWiki"` | verified | 2026-12-26 |
| Alibaba-PhpWind | 论坛社区 | `app="Alibaba-PhpWind"` | verified | 2026-12-26 |
| Tencent-Discuz | 论坛社区 | `app="Tencent-Discuz"` | verified | 2026-12-26 |
| vBulletin | 论坛社区 | `app="vBulletin"` | verified | 2026-12-26 |
| DISQUS | 论坛社区 | `app="DISQUS"` | verified | 2026-12-26 |
| 6KBBS | 论坛社区 | `app="6KBBS"` | verified | 2026-12-26 |
| Z_Blog-Blog | 论坛社区 | `app="Z_Blog-Blog"` | verified | 2026-12-26 |
| Z_Blog-BlogPHP | 论坛社区 | `app="Z_Blog-BlogPHP"` | verified | 2026-12-26 |
| ThinkSNS | 论坛社区 | `app="ThinkSNS"` | verified | 2026-12-26 |
| 360-主机卫士 | WAF | `app="360-主机卫士"` | verified | 2026-12-26 |
| 安全狗 | WAF | `app="安全狗"` | verified | 2026-12-26 |
| Websecurity-WAF | WAF | `app="Websecurity-WAF"` | verified | 2026-12-26 |
| WebRAY-WAF | WAF | `app="WebRAY-WAF"` | verified | 2026-12-26 |
| 威盾IIS防火墙 | WAF | `app="威盾IIS防火墙"` | verified | 2026-12-26 |
| 安慧网盾 | WAF | `app="安慧网盾"` | verified | 2026-12-26 |
| Safe3WAF | WAF | `app="Safe3WAF"` | verified | 2026-12-26 |
| AnZuWAF | WAF | `app="AnZuWAF"` | verified | 2026-12-26 |
| AppliCure-Dotdefender | WAF | `app="AppliCure-Dotdefender"` | verified | 2026-12-26 |
| MooseFS | 文件管理 | `app="MooseFS"` | verified | 2026-12-26 |
| 国家数字化学习资源中心系统 | 文件管理 | `app="国家数字化学习资源中心系统"` | verified | 2026-12-26 |
| Camera_Life-产品 | 文件管理 | `app="Camera_Life-产品"` | verified | 2026-12-26 |
| Epiware | 文件管理 | `app="Epiware"` | verified | 2026-12-26 |
| DELL-EMC-Documentum-Webtop | 文件管理 | `app="DELL-EMC-Documentum-Webtop"` | verified | 2026-12-26 |
| eXtplorer | 文件管理 | `app="eXtplorer"` | verified | 2026-12-26 |
| File-Upload-Manager | 文件管理 | `app="File-Upload-Manager"` | verified | 2026-12-26 |
| FileNice | 文件管理 | `app="FileNice"` | verified | 2026-12-26 |
| FileVista | 文件管理 | `app="FileVista"` | verified | 2026-12-26 |
| OpenDocMan | 文件管理 | `app="OpenDocMan"` | verified | 2026-12-26 |
| VERTIV-KVM切换器 | KVM切换器 | `app="VERTIV-KVM切换器"` | verified | 2026-12-26 |
| DELL-KVM切换器 | KVM切换器 | `app="DELL-KVM切换器"` | verified | 2026-12-26 |
| HP-切换器 | KVM切换器 | `app="HP-切换器"` | verified | 2026-12-26 |
| FUJITSU-KVM切换器 | KVM切换器 | `app="FUJITSU-KVM切换器"` | verified | 2026-12-26 |
| IBM-KVM切换器 | KVM切换器 | `app="IBM-KVM切换器"` | verified | 2026-12-26 |
| ATEN-KVM | KVM切换器 | `app="ATEN-KVM"` | verified | 2026-12-26 |
| CISCO-UCS-KVM | KVM切换器 | `app="CISCO-UCS-KVM"` | verified | 2026-12-26 |
| SANGFOR-身份认证系统 | 身份认证系统 | `app="SANGFOR-身份认证系统"` | verified | 2026-12-26 |
| 天融信-单点登录系统 | 身份认证系统 | `app="天融信-单点登录系统"` | verified | 2026-12-26 |
| MICRO_FOCUS-Novell-iChain | 身份认证系统 | `app="MICRO_FOCUS-Novell-iChain"` | verified | 2026-12-26 |
| Neusoft-NetEye统一登录 | 身份认证系统 | `app="Neusoft-NetEye统一登录"` | verified | 2026-12-26 |
| 火云网络工作室-网络用户管理系统 | 身份认证系统 | `app="火云网络工作室-网络用户管理系统"` | verified | 2026-12-26 |
| 盈高科技-入网规范管理系统 | 身份认证系统 | `app="盈高科技-入网规范管理系统"` | verified | 2026-12-26 |
| 派拉软件-统一身份管理系统 | 身份认证系统 | `app="派拉软件-统一身份管理系统"` | verified | 2026-12-26 |
| lnFogo-网络准入控制系统 | 身份认证系统 | `app="lnFogo-网络准入控制系统"` | verified | 2026-12-26 |
| lnFogo-无线准入系统 | 身份认证系统 | `app="lnFogo-无线准入系统"` | verified | 2026-12-26 |
| 汉领-身份认证与访问控制管理系统 | 身份认证系统 | `app="汉领-身份认证与访问控制管理系统"` | verified | 2026-12-26 |
| CISCO-ACE | 负载均衡 | `app="CISCO-ACE"` | verified | 2026-12-26 |
| Barracuda-LoadBalancer | 负载均衡 | `app="Barracuda-LoadBalancer"` | verified | 2026-12-26 |
| CoyotePoint-Load-Balancer | 负载均衡 | `app="CoyotePoint-Load-Balancer"` | verified | 2026-12-26 |
| JUNIPer-Load-Balancer | 负载均衡 | `app="JUNIPer-Load-Balancer"` | verified | 2026-12-26 |
| Array-负载均衡 | 负载均衡 | `app="Array-负载均衡"` | verified | 2026-12-26 |
| SANGFOR-应用交付管理系统 | 负载均衡 | `app="SANGFOR-应用交付管理系统"` | verified | 2026-12-26 |
| Parallel-Crystal-Load-Balancer | 负载均衡 | `app="Parallel-Crystal-Load-Balancer"` | verified | 2026-12-26 |
| FORTINET-AscenLink | 负载均衡 | `app="FORTINET-AscenLink"` | verified | 2026-12-26 |
| Mbedthis-Appweb | 嵌入式Web服务器 | `app="Mbedthis-Appweb"` | verified | 2026-12-26 |
| Schneider-WEB | 嵌入式Web服务器 | `app="Schneider-WEB"` | verified | 2026-12-26 |
| WIND-嵌入式服务器 | 嵌入式Web服务器 | `app="WIND-嵌入式服务器"` | verified | 2026-12-26 |
| ACME-EWS | 嵌入式Web服务器 | `app="ACME-EWS"` | verified | 2026-12-26 |
| GoAhead | 嵌入式Web服务器 | `app="GoAhead"` | verified | 2026-12-26 |
| axhttpd | 嵌入式Web服务器 | `app="axhttpd"` | verified | 2026-12-26 |
| AVTECH-Video-Web-Server | 嵌入式Web服务器 | `app="AVTECH-Video-Web-Server"` | verified | 2026-12-26 |
| wolfSSL-GoAhead-Webs | 嵌入式Web服务器 | `app="wolfSSL-GoAhead-Webs"` | verified | 2026-12-26 |
| iLON-SmartServer | 嵌入式Web服务器 | `app="iLON-SmartServer"` | verified | 2026-12-26 |
| arm_KEIL-Embedded-WEB-Server | 嵌入式Web服务器 | `app="arm_KEIL-Embedded-WEB-Server"` | verified | 2026-12-26 |
| Apple-MacBookPro | 笔记本 | `app="Apple-MacBookPro"` | verified | 2026-12-26 |
| HUAWEI-MateBook-X-Pro | 笔记本 | `app="HUAWEI-MateBook-X-Pro"` | verified | 2026-12-26 |
| SONY-VAIO | 笔记本 | `app="SONY-VAIO"` | verified | 2026-12-26 |
| FUJITSU-U536 | 笔记本 | `app="FUJITSU-U536"` | verified | 2026-12-26 |
| FUJITSU-LIFEBOO | 笔记本 | `app="FUJITSU-LIFEBOO"` | verified | 2026-12-26 |
| FUJITSU-Q556 | 笔记本 | `app="FUJITSU-Q556"` | verified | 2026-12-26 |
| TOSHIBA-C800 | 笔记本 | `app="TOSHIBA-C800"` | verified | 2026-12-26 |
| TOSHIBA-LAPTOP | 笔记本 | `app="TOSHIBA-LAPTOP"` | verified | 2026-12-26 |
| TOSHIBA-B554 | 笔记本 | `app="TOSHIBA-B554"` | verified | 2026-12-26 |
| BITMAIN-antminer | 区块链 | `app="BITMAIN-antminer"` | verified | 2026-12-26 |
| Awesome-Miner | 区块链 | `app="Awesome-Miner"` | verified | 2026-12-26 |
| MINEITOR-Mining-farm-montor | 区块链 | `app="MINEITOR-Mining-farm-montor"` | verified | 2026-12-26 |
| Minera | 区块链 | `app="Minera"` | verified | 2026-12-26 |
| Claymores-Ethereum-Dual-Miner | 区块链 | `app="Claymores-Ethereum-Dual-Miner"` | verified | 2026-12-26 |
| XMR-Stak-Monero-Miner | 区块链 | `app="XMR-Stak-Monero-Miner"` | verified | 2026-12-26 |
| Ethereum_miner | 区块链 | `app="Ethereum_miner"` | verified | 2026-12-26 |
| XMR-Stak-Miner | 区块链 | `app="XMR-Stak-Miner"` | verified | 2026-12-26 |
| Baikal-Miner | 区块链 | `app="Baikal-Miner"` | verified | 2026-12-26 |
| miningcore-ui | 区块链 | `app="miningcore-ui"` | verified | 2026-12-26 |
| 电视索贝文稿系统 | 文档管理 | `app="电视索贝文稿系统"` | verified | 2026-12-26 |
| 东软智能档案管理系统 | 文档管理 | `app="东软智能档案管理系统"` | verified | 2026-12-26 |
| 税务档案管理系统 | 文档管理 | `app="税务档案管理系统"` | verified | 2026-12-26 |
| 52midas文档管理系统 | 文档管理 | `app="52midas文档管理系统"` | verified | 2026-12-26 |
| Api接口文档管理系统 | 文档管理 | `app="Api接口文档管理系统"` | verified | 2026-12-26 |
| API集市-文档管理系统 | 文档管理 | `app="API集市-文档管理系统"` | verified | 2026-12-26 |
| ApiSystem文档管理系统 | 文档管理 | `app="ApiSystem文档管理系统"` | verified | 2026-12-26 |
| BOEU-文档管理系统 | 文档管理 | `app="BOEU-文档管理系统"` | verified | 2026-12-26 |
| E6文档管理系统(旗舰版) | 文档管理 | `app="E6文档管理系统(旗舰版)"` | verified | 2026-12-26 |
| E6文档管理系统(标准版) | 文档管理 | `app="E6文档管理系统(标准版)"` | verified | 2026-12-26 |
| Adiscon-LogAnalyzer | 日志分析系统 | `app="Adiscon-LogAnalyzer"` | verified | 2026-12-26 |
| Octopussy | 日志分析系统 | `app="Octopussy"` | verified | 2026-12-26 |
| Novell-Sentinel-Log-Manager | 日志分析系统 | `app="Novell-Sentinel-Log-Manager"` | verified | 2026-12-26 |
| SAWMILI-Sawmill | 日志分析系统 | `app="SAWMILI-Sawmill"` | verified | 2026-12-26 |
| WebSideStory | 日志分析系统 | `app="WebSideStory"` | verified | 2026-12-26 |
| Ultrastats | 日志分析系统 | `app="Ultrastats"` | verified | 2026-12-26 |
| Informatics-PowerCenter | 日志分析系统 | `app="Informatics-PowerCenter"` | verified | 2026-12-26 |
| graylog | 日志分析系统 | `app="graylog"` | verified | 2026-12-26 |
| FORTINET-FortiAnalyzer | 日志分析系统 | `app="FORTINET-FortiAnalyzer"` | verified | 2026-12-26 |
| 网优先锋-日志管理系统 | 日志分析系统 | `app="网优先锋-日志管理系统"` | verified | 2026-12-26 |
| NetApp-Data-ONTAP | 存储管理 | `app="NetApp-Data-ONTAP"` | verified | 2026-12-26 |
| HUAWEI-ISM | 存储管理 | `app="HUAWEI-ISM"` | verified | 2026-12-26 |
| H3C-UIS | 存储管理 | `app="H3C-UIS"` | verified | 2026-12-26 |
| Synology-DMS | 存储管理 | `app="Synology-DMS"` | verified | 2026-12-26 |
| AliyunOSS | 存储管理 | `app="AliyunOSS"` | verified | 2026-12-26 |
| NetApp-NetApp-Release-7.3.6 | 存储管理 | `app="NetApp-NetApp-Release-7.3.6"` | verified | 2026-12-26 |
| NetApp-NetApp-Release-7.2.4 | 存储管理 | `app="NetApp-NetApp-Release-7.2.4"` | verified | 2026-12-26 |
| Oracle-Commerce-Cloud | 云计算 | `app="Oracle-Commerce-Cloud"` | verified | 2026-12-26 |
| amazon-云服务器 | 云计算 | `app="amazon-云服务器"` | verified | 2026-12-26 |
| Matillion-ETL | 云计算 | `app="Matillion-ETL"` | verified | 2026-12-26 |
| bluep私有云服务 | 云计算 | `app="bluep私有云服务"` | verified | 2026-12-26 |
| CCW云服务系统 | 云计算 | `app="CCW云服务系统"` | verified | 2026-12-26 |
| 拇指云服务管理系统 | 云计算 | `app="拇指云服务管理系统"` | verified | 2026-12-26 |
| 用户中心-SSRRME云服务 | 云计算 | `app="用户中心-SSRRME云服务"` | verified | 2026-12-26 |
| ZKEYS公有云业务管理系统安装程序 | 云计算 | `app="ZKEYS公有云业务管理系统安装程序"` | verified | 2026-12-26 |
| ZKEYS公有云业务管理系统 | 云计算 | `app="ZKEYS公有云业务管理系统"` | verified | 2026-12-26 |
| RAPID7-Metasploit | 黑客工具 | `app="RAPID7-Metasploit"` | verified | 2026-12-26 |
| tenable-Nessus | 黑客工具 | `app="tenable-Nessus"` | verified | 2026-12-26 |
| NeXpose-Security-Console | 黑客工具 | `app="NeXpose-Security-Console"` | verified | 2026-12-26 |
| Burp-Collaborator | 黑客工具 | `app="Burp-Collaborator"` | verified | 2026-12-26 |
| Gophish | 黑客工具 | `app="Gophish"` | verified | 2026-12-26 |
| nps | 黑客工具 | `app="nps"` | verified | 2026-12-26 |
| PortSwigger-Burp-Suite | 黑客工具 | `app="PortSwigger-Burp-Suite"` | verified | 2026-12-26 |
| Greenbone | 黑客工具 | `app="Greenbone"` | verified | 2026-12-26 |
| COBALTSTRIKE-团队服务器 | 黑客工具 | `app="COBALTSTRIKE-团队服务器"` | verified | 2026-12-26 |
| Invicti-AWVS | 黑客工具 | `app="Invicti-AWVS"` | verified | 2026-12-26 |
| Parallels-Plesk-Panel | 托管平台 | `app="Parallels-Plesk-Panel"` | verified | 2026-12-26 |
| BlueOnyx | 托管平台 | `app="BlueOnyx"` | verified | 2026-12-26 |
| easyPress | 托管平台 | `app="easyPress"` | verified | 2026-12-26 |
| RapidSite | 托管平台 | `app="RapidSite"` | verified | 2026-12-26 |
| rackstar-Server-Appliance-OS | 托管平台 | `app="rackstar-Server-Appliance-OS"` | verified | 2026-12-26 |
| thehostIngtool | 托管平台 | `app="thehostIngtool"` | verified | 2026-12-26 |
| TENON-iTools | 托管平台 | `app="TENON-iTools"` | verified | 2026-12-26 |
| Virtualmin | 托管平台 | `app="Virtualmin"` | verified | 2026-12-26 |
| CloudBlue-H-Sphere | 托管平台 | `app="CloudBlue-H-Sphere"` | verified | 2026-12-26 |
| CM4all-Webserver | 托管平台 | `app="CM4all-Webserver"` | verified | 2026-12-26 |
| Ruijie-应用控制引擎 | 流量管理 | `app="Ruijie-应用控制引擎"` | verified | 2026-12-26 |
| GenieATM | 流量管理 | `app="GenieATM"` | verified | 2026-12-26 |
| 天融信-TopFlow | 流量管理 | `app="天融信-TopFlow"` | verified | 2026-12-26 |
| darkstat | 流量管理 | `app="darkstat"` | verified | 2026-12-26 |
| NSFOCUS-NTA | 流量管理 | `app="NSFOCUS-NTA"` | verified | 2026-12-26 |
| Hillstone-流量管理 | 流量管理 | `app="Hillstone-流量管理"` | verified | 2026-12-26 |
| SolarWinds-流量管理 | 流量管理 | `app="SolarWinds-流量管理"` | verified | 2026-12-26 |
| ZOHO-流量管理 | 流量管理 | `app="ZOHO-流量管理"` | verified | 2026-12-26 |
| 网康科技-智能流量管理系统 | 流量管理 | `app="网康科技-智能流量管理系统"` | verified | 2026-12-26 |
| EGG流量管理系统 | 流量管理 | `app="EGG流量管理系统"` | verified | 2026-12-26 |
| Google-Analytics | 统计分析 | `app="Google-Analytics"` | verified | 2026-12-26 |
| 阿里巴巴-CNZZ | 统计分析 | `app="阿里巴巴-CNZZ"` | verified | 2026-12-26 |
| Baidu-统计 | 统计分析 | `app="Baidu-统计"` | verified | 2026-12-26 |
| AWStats-misc-tracker | 统计分析 | `app="AWStats-misc-tracker"` | verified | 2026-12-26 |
| advancedwebstats | 统计分析 | `app="advancedwebstats"` | verified | 2026-12-26 |
| 51yes | 统计分析 | `app="51yes"` | verified | 2026-12-26 |
| Piwik | 统计分析 | `app="Piwik"` | verified | 2026-12-26 |
| iPinYou | 统计分析 | `app="iPinYou"` | verified | 2026-12-26 |
| ATLASSIAN-FishEye | 源代码管理 | `app="ATLASSIAN-FishEye"` | verified | 2026-12-26 |
| VISUALSVN | 源代码管理 | `app="VISUALSVN"` | verified | 2026-12-26 |
| BITKEEPER-产品 | 源代码管理 | `app="BITKEEPER-产品"` | verified | 2026-12-26 |
| cgit | 源代码管理 | `app="cgit"` | verified | 2026-12-26 |
| Gitorious | 源代码管理 | `app="Gitorious"` | verified | 2026-12-26 |
| git | 源代码管理 | `app="git"` | verified | 2026-12-26 |
| mercurial | 源代码管理 | `app="mercurial"` | verified | 2026-12-26 |
| APACHE-Subversion | 源代码管理 | `app="APACHE-Subversion"` | verified | 2026-12-26 |
| 天融信-网络审计系统 | 安全审计 | `app="天融信-网络审计系统"` | verified | 2026-12-26 |
| 安恒信息-明御综合日志审计 | 安全审计 | `app="安恒信息-明御综合日志审计"` | verified | 2026-12-26 |
| 思福迪-LOGBASE | 安全审计 | `app="思福迪-LOGBASE"` | verified | 2026-12-26 |
| union-HAC | 安全审计 | `app="union-HAC"` | verified | 2026-12-26 |
| OMAudit | 安全审计 | `app="OMAudit"` | verified | 2026-12-26 |
| H3C-SecPath-运维审计系统 | 安全审计 | `app="H3C-SecPath-运维审计系统"` | verified | 2026-12-26 |
| 启明星辰-天玥网络安全审计 | 安全审计 | `app="启明星辰-天玥网络安全审计"` | verified | 2026-12-26 |
| 网御-网络审计系统 | 安全审计 | `app="网御-网络审计系统"` | verified | 2026-12-26 |
| SEENTECH-网络哨兵 | 安全审计 | `app="SEENTECH-网络哨兵"` | verified | 2026-12-26 |
| 奇安信-代码卫士 | 安全审计 | `app="奇安信-代码卫士"` | verified | 2026-12-26 |
| 惠尔顿-上网行为管理系统 | 上网行为管理系统 | `app="惠尔顿-上网行为管理系统"` | verified | 2026-12-26 |
| 网御星云-上网行为管理系统 | 上网行为管理系统 | `app="网御星云-上网行为管理系统"` | verified | 2026-12-26 |
| Ruijie-上网行为管理 | 上网行为管理系统 | `app="Ruijie-上网行为管理"` | verified | 2026-12-26 |
| 惠尔顿-上网行为管理 | 上网行为管理系统 | `app="惠尔顿-上网行为管理"` | verified | 2026-12-26 |
| IP_COM-深度上网行为管理 | 上网行为管理系统 | `app="IP_COM-深度上网行为管理"` | verified | 2026-12-26 |
| LYX-NSG-上网行为管理系统 | 上网行为管理系统 | `app="LYX-NSG-上网行为管理系统"` | verified | 2026-12-26 |
| 启明星辰-天玥互联网行为管控 | 上网行为管理系统 | `app="启明星辰-天玥互联网行为管控"` | verified | 2026-12-26 |
| byzoro-Smart | 上网行为管理系统 | `app="byzoro-Smart"` | verified | 2026-12-26 |
| 宽广智通-企智通上网行为管理 | 上网行为管理系统 | `app="宽广智通-企智通上网行为管理"` | verified | 2026-12-26 |
| 数游科技-DSIS多媒体信息发布系统 | 户外广告 | `app="数游科技-DSIS多媒体信息发布系统"` | verified | 2026-12-26 |
| SMA-Sunny-Matrix | 户外广告 | `app="SMA-Sunny-Matrix"` | verified | 2026-12-26 |
| 亮钻科技-iDS联网数字标牌管理系统 | 户外广告 | `app="亮钻科技-iDS联网数字标牌管理系统"` | verified | 2026-12-26 |
| CISCO-Vision-Dynamic-Signage-Director | 户外广告 | `app="CISCO-Vision-Dynamic-Signage-Director"` | verified | 2026-12-26 |
| 数字标牌数据发布管理平台 | 户外广告 | `app="数字标牌数据发布管理平台"` | verified | 2026-12-26 |
| ADSS-高级数字标牌系统 | 户外广告 | `app="ADSS-高级数字标牌系统"` | verified | 2026-12-26 |
| DSM联网数字标牌管理系统 | 户外广告 | `app="DSM联网数字标牌管理系统"` | verified | 2026-12-26 |
| IPUB联网数字标牌管理系统 | 户外广告 | `app="IPUB联网数字标牌管理系统"` | verified | 2026-12-26 |
| nPUB联网数字标牌管理系统 | 户外广告 | `app="nPUB联网数字标牌管理系统"` | verified | 2026-12-26 |
| TRIPP_LITE-PowerAlert | UPS监控 | `app="TRIPP_LITE-PowerAlert"` | verified | 2026-12-26 |
| Nagios-UPS监控 | UPS监控 | `app="Nagios-UPS监控"` | verified | 2026-12-26 |
| EMERSON-RDU | UPS监控 | `app="EMERSON-RDU"` | verified | 2026-12-26 |
| EATON-Monitored-ePDU | UPS监控 | `app="EATON-Monitored-ePDU"` | verified | 2026-12-26 |
| UMG511 | UPS监控 | `app="UMG511"` | verified | 2026-12-26 |
| UMG605 | UPS监控 | `app="UMG605"` | verified | 2026-12-26 |
| riello-100 | UPS监控 | `app="riello-100"` | verified | 2026-12-26 |
| Observa_Telecom-产品 | 电信、邮政行业 | `app="Observa_Telecom-产品"` | verified | 2026-12-26 |
| phpDealerLocator | 电信、邮政行业 | `app="phpDealerLocator"` | verified | 2026-12-26 |
| Airspan-BSDU | 电信、邮政行业 | `app="Airspan-BSDU"` | verified | 2026-12-26 |
| Airspan-BSR | 电信、邮政行业 | `app="Airspan-BSR"` | verified | 2026-12-26 |
| Airspan-SPR | 电信、邮政行业 | `app="Airspan-SPR"` | verified | 2026-12-26 |
| COMMSCOPE-CHPMAX5000 | 电信、邮政行业 | `app="COMMSCOPE-CHPMAX5000"` | verified | 2026-12-26 |
| Das-Management-System | 电信、邮政行业 | `app="Das-Management-System"` | verified | 2026-12-26 |
| PORTA_ONE-PortaBilling | 电信、邮政行业 | `app="PORTA_ONE-PortaBilling"` | verified | 2026-12-26 |
| GILAT-SATELLITE-NETWORKS-SE-II-VSAT-ACCESS | 电信、邮政行业 | `app="GILAT-SATELLITE-NETWORKS-SE-II-VSAT-ACCESS"` | verified | 2026-12-26 |
| PLDSEC-SMS | 堡垒机 | `app="PLDSEC-SMS"` | verified | 2026-12-26 |
| NSFOCUS-堡垒机 | 堡垒机 | `app="NSFOCUS-堡垒机"` | verified | 2026-12-26 |
| NSFOCUS-SAS | 堡垒机 | `app="NSFOCUS-SAS"` | verified | 2026-12-26 |
| 碉堡堡垒机-产品 | 堡垒机 | `app="碉堡堡垒机-产品"` | verified | 2026-12-26 |
| 齐治科技-堡垒机 | 堡垒机 | `app="齐治科技-堡垒机"` | verified | 2026-12-26 |
| ZOHO-ManageEngine-ADAudit | 堡垒机 | `app="ZOHO-ManageEngine-ADAudit"` | verified | 2026-12-26 |
| 圣博润-IT内控堡垒主机 | 堡垒机 | `app="圣博润-IT内控堡垒主机"` | verified | 2026-12-26 |
| JumpServer-堡垒机 | 堡垒机 | `app="JumpServer-堡垒机"` | verified | 2026-12-26 |
| PLDSEC-Core4A-UTM | 堡垒机 | `app="PLDSEC-Core4A-UTM"` | verified | 2026-12-26 |
| gitee-CheungSSH | 堡垒机 | `app="gitee-CheungSSH"` | verified | 2026-12-26 |
| ZTE-警情研判系统 | 公安行业 | `app="ZTE-警情研判系统"` | verified | 2026-12-26 |
| JWM-巡更产品 | 公安行业 | `app="JWM-巡更产品"` | verified | 2026-12-26 |
| 华德安-移动执法终端 | 公安行业 | `app="华德安-移动执法终端"` | verified | 2026-12-26 |
| 天行网安-数据整合服务系统 | 公安行业 | `app="天行网安-数据整合服务系统"` | verified | 2026-12-26 |
| 国保金泰-公司产品 | 公安行业 | `app="国保金泰-公司产品"` | verified | 2026-12-26 |
| 警翼-公司产品 | 公安行业 | `app="警翼-公司产品"` | verified | 2026-12-26 |
| 瑞思科技-公司产品 | 公安行业 | `app="瑞思科技-公司产品"` | verified | 2026-12-26 |
| 警翼-消防移动电子证据管理 | 公安行业 | `app="警翼-消防移动电子证据管理"` | verified | 2026-12-26 |
| 长信泰康-见证者执法记录仪 | 公安行业 | `app="长信泰康-见证者执法记录仪"` | verified | 2026-12-26 |
| 辰锐信息-视频安全接入系统 | 公安行业 | `app="辰锐信息-视频安全接入系统"` | verified | 2026-12-26 |
| 苏亚星-校园管理系统 | 教学考试系统 | `app="苏亚星-校园管理系统"` | verified | 2026-12-26 |
| Blackboard-公司产品 | 教学考试系统 | `app="Blackboard-公司产品"` | verified | 2026-12-26 |
| 创星伟业校园网群 | 教学考试系统 | `app="创星伟业校园网群"` | verified | 2026-12-26 |
| 正方软件-教务管理系统 | 教学考试系统 | `app="正方软件-教务管理系统"` | verified | 2026-12-26 |
| 讯飞乐知行-公司产品 | 教学考试系统 | `app="讯飞乐知行-公司产品"` | verified | 2026-12-26 |
| 时代光华-e-Learning | 教学考试系统 | `app="时代光华-e-Learning"` | verified | 2026-12-26 |
| URP-综合教务系统 | 教学考试系统 | `app="URP-综合教务系统"` | verified | 2026-12-26 |
| 天柏信息-在线培训考试系统 | 教学考试系统 | `app="天柏信息-在线培训考试系统"` | verified | 2026-12-26 |
| 汉码软件-公司产品 | 教学考试系统 | `app="汉码软件-公司产品"` | verified | 2026-12-26 |
| PHPEMS-考试系统 | 教学考试系统 | `app="PHPEMS-考试系统"` | verified | 2026-12-26 |
| 易瑞授权访问系统 | 访问控制系统 | `app="易瑞授权访问系统"` | verified | 2026-12-26 |
| ALCASAR | 访问控制系统 | `app="ALCASAR"` | verified | 2026-12-26 |
| Honeywell-NetAXS | 访问控制系统 | `app="Honeywell-NetAXS"` | verified | 2026-12-26 |
| Broadwin-WebAccess | 访问控制系统 | `app="Broadwin-WebAccess"` | verified | 2026-12-26 |
| DELL-Remote-Access-Controller | 访问控制系统 | `app="DELL-Remote-Access-Controller"` | verified | 2026-12-26 |
| DELL-Remote-Access-Device | 访问控制系统 | `app="DELL-Remote-Access-Device"` | verified | 2026-12-26 |
| 安恒信息-明御运维审计与风险控制系统 | 访问控制系统 | `app="安恒信息-明御运维审计与风险控制系统"` | verified | 2026-12-26 |
| Oracle-Access-Manager | 访问控制系统 | `app="Oracle-Access-Manager"` | verified | 2026-12-26 |
| SMART_SOFT-VCard-Server | 访问控制系统 | `app="SMART_SOFT-VCard-Server"` | verified | 2026-12-26 |
| IBM-Tivoli-Access-Manager | 访问控制系统 | `app="IBM-Tivoli-Access-Manager"` | verified | 2026-12-26 |
| APACHE-Axis2 | Web-Service | `app="APACHE-Axis2"` | verified | 2026-12-26 |
| WebBuilder | Web-Service | `app="WebBuilder"` | verified | 2026-12-26 |
| gSOAP | Web-Service | `app="gSOAP"` | verified | 2026-12-26 |
| ScrewTurn-Wiki-Web-Services | Web-Service | `app="ScrewTurn-Wiki-Web-Services"` | verified | 2026-12-26 |
| SIMS-Web-Service | Web-Service | `app="SIMS-Web-Service"` | verified | 2026-12-26 |
| Microsoft-Kestrel-server | Web-Service | `app="Microsoft-Kestrel-server"` | verified | 2026-12-26 |
| Baidu-BWS | Web-Service | `app="Baidu-BWS"` | verified | 2026-12-26 |
| 哆点DRCOM-公司产品 | Web-Service | `app="哆点DRCOM-公司产品"` | verified | 2026-12-26 |
| 监控系统 | 机房监控 | `app="监控系统"` | verified | 2026-12-26 |
| 深圳计通-机房环境监控系统 | 机房监控 | `app="深圳计通-机房环境监控系统"` | verified | 2026-12-26 |
| Schneider-APC-Env-Monitor | 机房监控 | `app="Schneider-APC-Env-Monitor"` | verified | 2026-12-26 |
| APC-InfraStruXure-Manager | 机房监控 | `app="APC-InfraStruXure-Manager"` | verified | 2026-12-26 |
| XBROTHER-机房监控 | 机房监控 | `app="XBROTHER-机房监控"` | verified | 2026-12-26 |
| HEJIA-机房监控 | 机房监控 | `app="HEJIA-机房监控"` | verified | 2026-12-26 |
| RLE-Environmental-Monitor | 机房监控 | `app="RLE-Environmental-Monitor"` | verified | 2026-12-26 |
| SUNWE-EMS2600 | 机房监控 | `app="SUNWE-EMS2600"` | verified | 2026-12-26 |
| EnviroMon-securityHawk8 | 机房监控 | `app="EnviroMon-securityHawk8"` | verified | 2026-12-26 |
| Hybrid-Cluster | 云主机 | `app="Hybrid-Cluster"` | verified | 2026-12-26 |
| 云巅-iConn终端用户计算 | 云主机 | `app="云巅-iConn终端用户计算"` | verified | 2026-12-26 |
| amazon-AWS-Elastic-Beanstalk | 云主机 | `app="amazon-AWS-Elastic-Beanstalk"` | verified | 2026-12-26 |
| Arvixe-虚拟主机 | 云主机 | `app="Arvixe-虚拟主机"` | verified | 2026-12-26 |
| 东微智能-MCN-600 | 云主机 | `app="东微智能-MCN-600"` | verified | 2026-12-26 |
| amazon-Cloud-Drive | 云主机 | `app="amazon-Cloud-Drive"` | verified | 2026-12-26 |
| antMan | 云主机 | `app="antMan"` | verified | 2026-12-26 |
| 云主机控制台 | 云主机 | `app="云主机控制台"` | verified | 2026-12-26 |
| 京东云面板 | 云主机 | `app="京东云面板"` | verified | 2026-12-26 |
| 天融信-脆弱性扫描与管理系统 | 漏洞扫描 | `app="天融信-脆弱性扫描与管理系统"` | verified | 2026-12-26 |
| 天融信-网站监测与自动修复系统 | 漏洞扫描 | `app="天融信-网站监测与自动修复系统"` | verified | 2026-12-26 |
| NSFOCUS-RSAS | 漏洞扫描 | `app="NSFOCUS-RSAS"` | verified | 2026-12-26 |
| NSFOCUS-WVSS | 漏洞扫描 | `app="NSFOCUS-WVSS"` | verified | 2026-12-26 |
| NSFOCUS-极光自助扫描Agent | 漏洞扫描 | `app="NSFOCUS-极光自助扫描Agent"` | verified | 2026-12-26 |
| IBM-Watchfire | 漏洞扫描 | `app="IBM-Watchfire"` | verified | 2026-12-26 |
| 启明星辰-天镜脆弱性扫描与管理系统 | 漏洞扫描 | `app="启明星辰-天镜脆弱性扫描与管理系统"` | verified | 2026-12-26 |
| YXLinK-扫描器 | 漏洞扫描 | `app="YXLinK-扫描器"` | verified | 2026-12-26 |
| 安恒信息-明鉴网站安全监测平台 | 漏洞扫描 | `app="安恒信息-明鉴网站安全监测平台"` | verified | 2026-12-26 |
| 终端安全管理系统报表系统 | 终端安全 | `app="终端安全管理系统报表系统"` | verified | 2026-12-26 |
| 360网神移动终端安全管理系统管理中心 | 终端安全 | `app="360网神移动终端安全管理系统管理中心"` | verified | 2026-12-26 |
| 360天擎终端安全管理系统 | 终端安全 | `app="360天擎终端安全管理系统"` | verified | 2026-12-26 |
| InforCube-主机安全及管理系统 | 终端安全 | `app="InforCube-主机安全及管理系统"` | verified | 2026-12-26 |
| 主机安全防护系统 | 终端安全 | `app="主机安全防护系统"` | verified | 2026-12-26 |
| 中软统一终端安全管理系统8.0 | 终端安全 | `app="中软统一终端安全管理系统8.0"` | verified | 2026-12-26 |
| 中软统一终端安全管理系统9.0 | 终端安全 | `app="中软统一终端安全管理系统9.0"` | verified | 2026-12-26 |
| 中软统一终端安全管理系统-UEM8.0 | 终端安全 | `app="中软统一终端安全管理系统-UEM8.0"` | verified | 2026-12-26 |
| 瑞星企业终端安全管理系统软件 | 终端安全 | `app="瑞星企业终端安全管理系统软件"` | verified | 2026-12-26 |
| Phacility-Phabricator | 协作产品 | `app="Phacility-Phabricator"` | verified | 2026-12-26 |
| Review_Board-产品 | 协作产品 | `app="Review_Board-产品"` | verified | 2026-12-26 |
| phpMyBible | 协作产品 | `app="phpMyBible"` | verified | 2026-12-26 |
| WebIssues | 协作产品 | `app="WebIssues"` | verified | 2026-12-26 |
| DELL-SonicWALL-SRA-1600 | 协作产品 | `app="DELL-SonicWALL-SRA-1600"` | verified | 2026-12-26 |
| DELL-SonicWALL-SRA-4600 | 协作产品 | `app="DELL-SonicWALL-SRA-4600"` | verified | 2026-12-26 |
| DELL-SonicWALL-SRA-Virtual-Appliance | 协作产品 | `app="DELL-SonicWALL-SRA-Virtual-Appliance"` | verified | 2026-12-26 |
| 北信源-豆豆IM | 协作产品 | `app="北信源-豆豆IM"` | verified | 2026-12-26 |
| CITEC-建筑消防设施联网检测系统 | 协作产品 | `app="CITEC-建筑消防设施联网检测系统"` | verified | 2026-12-26 |
| APC-UPS-Management-Card | UPS | `app="APC-UPS-Management-Card"` | verified | 2026-12-26 |
| EATON-ConnectUPSX | UPS | `app="EATON-ConnectUPSX"` | verified | 2026-12-26 |
| META_TEC-UPS-Card | UPS | `app="META_TEC-UPS-Card"` | verified | 2026-12-26 |
| EMERSON-Network-Power | UPS | `app="EMERSON-Network-Power"` | verified | 2026-12-26 |
| GE_Digital-UPS | UPS | `app="GE_Digital-UPS"` | verified | 2026-12-26 |
| Schneider-APC-PDU | UPS | `app="Schneider-APC-PDU"` | verified | 2026-12-26 |
| DELL-Management-Card | UPS | `app="DELL-Management-Card"` | verified | 2026-12-26 |
| DELTA-Power-System | UPS | `app="DELTA-Power-System"` | verified | 2026-12-26 |
| EATON-5P-1550 | UPS | `app="EATON-5P-1550"` | verified | 2026-12-26 |
| WM-Server | 即插即用设备 | `app="WM-Server"` | verified | 2026-12-26 |
| Plug_and_Play-SCADA | 即插即用设备 | `app="Plug_and_Play-SCADA"` | verified | 2026-12-26 |
| TI-DM8127 | 即插即用设备 | `app="TI-DM8127"` | verified | 2026-12-26 |
| TI-DM812x | 即插即用设备 | `app="TI-DM812x"` | verified | 2026-12-26 |
| IN1606-0A-44-60 | 即插即用设备 | `app="IN1606-0A-44-60"` | verified | 2026-12-26 |
| IN1606-0E-B4-CC | 即插即用设备 | `app="IN1606-0E-B4-CC"` | verified | 2026-12-26 |
| IN1606-0E-B5-63 | 即插即用设备 | `app="IN1606-0E-B5-63"` | verified | 2026-12-26 |
| IN1608 | 即插即用设备 | `app="IN1608"` | verified | 2026-12-26 |
| IN1608-IPCP-SA | 即插即用设备 | `app="IN1608-IPCP-SA"` | verified | 2026-12-26 |
| IN1608-MA-70 | 即插即用设备 | `app="IN1608-MA-70"` | verified | 2026-12-26 |
| FIREEYE | 威胁情报 | `app="FIREEYE"` | verified | 2026-12-26 |
| CISCO-AMP | 威胁情报 | `app="CISCO-AMP"` | verified | 2026-12-26 |
| RISING-网络安全预警系统 | 威胁情报 | `app="RISING-网络安全预警系统"` | verified | 2026-12-26 |
| 兰云科技-兰眼威胁感知系统 | 威胁情报 | `app="兰云科技-兰眼威胁感知系统"` | verified | 2026-12-26 |
| 奇安信-天眼 | 威胁情报 | `app="奇安信-天眼"` | verified | 2026-12-26 |
| VECTRA-公司产品 | 威胁情报 | `app="VECTRA-公司产品"` | verified | 2026-12-26 |
| WebRAY-RaySaas | 威胁情报 | `app="WebRAY-RaySaas"` | verified | 2026-12-26 |
| ThreatConnect-Platform | 威胁情报 | `app="ThreatConnect-Platform"` | verified | 2026-12-26 |
| SECBI-产品 | 威胁情报 | `app="SECBI-产品"` | verified | 2026-12-26 |
| 奇安信-分析平台 | 威胁情报 | `app="奇安信-分析平台"` | verified | 2026-12-26 |
| VANGE-网格 | 金融行业 | `app="VANGE-网格"` | verified | 2026-12-26 |
| IM-Plus保险行销综合管理系统 | 金融行业 | `app="IM-Plus保险行销综合管理系统"` | verified | 2026-12-26 |
| 亚太财险保单数据查询系统 | 金融行业 | `app="亚太财险保单数据查询系统"` | verified | 2026-12-26 |
| 泰然保险综合管理系统 | 金融行业 | `app="泰然保险综合管理系统"` | verified | 2026-12-26 |
| 金贷信贷综合管理系统-5.0 | 金融行业 | `app="金贷信贷综合管理系统-5.0"` | verified | 2026-12-26 |
| 中国证券业协会面授培训系统 | 金融行业 | `app="中国证券业协会面授培训系统"` | verified | 2026-12-26 |
| 人寿保险核心业务系统 | 金融行业 | `app="人寿保险核心业务系统"` | verified | 2026-12-26 |
| ｅ保通电子保单系统 | 金融行业 | `app="ｅ保通电子保单系统"` | verified | 2026-12-26 |
| 保险核心业务系统 | 金融行业 | `app="保险核心业务系统"` | verified | 2026-12-26 |
| 保险经纪核心业务系统 | 金融行业 | `app="保险经纪核心业务系统"` | verified | 2026-12-26 |
| CISCO-DLT | 数据防丢失 | `app="CISCO-DLT"` | verified | 2026-12-26 |
| TIPPAY-天锐绿盾DLP系统 | 数据防丢失 | `app="TIPPAY-天锐绿盾DLP系统"` | verified | 2026-12-26 |
| HongAn-Heimdall-DLP | 数据防丢失 | `app="HongAn-Heimdall-DLP"` | verified | 2026-12-26 |
| HongAn-Heimdall-DLP数据泄漏防护系统-V2.2 | 数据防丢失 | `app="HongAn-Heimdall-DLP数据泄漏防护系统-V2.2"` | verified | 2026-12-26 |
| 天融信-数据防泄漏系统 | 数据防丢失 | `app="天融信-数据防泄漏系统"` | verified | 2026-12-26 |
| SOMANSA-DLP+Center | 数据防丢失 | `app="SOMANSA-DLP+Center"` | verified | 2026-12-26 |
| cirrus_gate-DLP平台 | 数据防丢失 | `app="cirrus_gate-DLP平台"` | verified | 2026-12-26 |
| 腾讯-数据安全治理平台 | 数据防丢失 | `app="腾讯-数据安全治理平台"` | verified | 2026-12-26 |
| DDNS-公司产品 | DNS服务器 | `app="DDNS-公司产品"` | verified | 2026-12-26 |
| POWERDNS | DNS服务器 | `app="POWERDNS"` | verified | 2026-12-26 |
| MiReeNe-Webdns | DNS服务器 | `app="MiReeNe-Webdns"` | verified | 2026-12-26 |
| neustar-UltraDNS | DNS服务器 | `app="neustar-UltraDNS"` | verified | 2026-12-26 |
| XiMO-智能DNS服务器 | DNS服务器 | `app="XiMO-智能DNS服务器"` | verified | 2026-12-26 |
| ZDNS | DNS服务器 | `app="ZDNS"` | verified | 2026-12-26 |
| NLNETLABS-NLnet-NSD | DNS服务器 | `app="NLNETLABS-NLnet-NSD"` | verified | 2026-12-26 |
| Microsoft-DNS | DNS服务器 | `app="Microsoft-DNS"` | verified | 2026-12-26 |
| NLNETLABS-UNBOUND | DNS服务器 | `app="NLNETLABS-UNBOUND"` | verified | 2026-12-26 |
| DPtech-UAG3000-CE | IDS | `app="DPtech-UAG3000-CE"` | verified | 2026-12-26 |
| DPtech-UAG3000-ME | IDS | `app="DPtech-UAG3000-ME"` | verified | 2026-12-26 |
| DPtech-UAG3000-MM | IDS | `app="DPtech-UAG3000-MM"` | verified | 2026-12-26 |
| DPtech-UAG3000-MA | IDS | `app="DPtech-UAG3000-MA"` | verified | 2026-12-26 |
| DPtech-UAG3000-MS | IDS | `app="DPtech-UAG3000-MS"` | verified | 2026-12-26 |
| 天融信入侵检测系统TopSentry | IDS | `app="天融信入侵检测系统TopSentry"` | verified | 2026-12-26 |
| 天阗入侵检测与管理系统V7.0 | IDS | `app="天阗入侵检测与管理系统V7.0"` | verified | 2026-12-26 |
| F_Secure-Anti-Virus | 安全软件 | `app="F_Secure-Anti-Virus"` | verified | 2026-12-26 |
| keyreporter | 安全软件 | `app="keyreporter"` | verified | 2026-12-26 |
| KeyTalk-HTML-server | 安全软件 | `app="KeyTalk-HTML-server"` | verified | 2026-12-26 |
| Symantec-Endpoint-Protection-Manager | 安全软件 | `app="Symantec-Endpoint-Protection-Manager"` | verified | 2026-12-26 |
| Bitdefender-GravityZone | 安全软件 | `app="Bitdefender-GravityZone"` | verified | 2026-12-26 |
| Contrast-Security-Contrast-Security | 安全软件 | `app="Contrast-Security-Contrast-Security"` | verified | 2026-12-26 |
| Dunbar-Cyphon | 安全软件 | `app="Dunbar-Cyphon"` | verified | 2026-12-26 |
| 腾讯-Cloud-WAF | 网站云防护 | `app="腾讯-Cloud-WAF"` | verified | 2026-12-26 |
| GreatHorn-GreatHorn | 网站云防护 | `app="GreatHorn-GreatHorn"` | verified | 2026-12-26 |
| GuardiCore-Centra-Security-Platform | 网站云防护 | `app="GuardiCore-Centra-Security-Platform"` | verified | 2026-12-26 |
| 360wzws/1.1 | 网站云防护 | `app="360wzws/1.1"` | verified | 2026-12-26 |
| 金电网安网站防护系统 | 网站云防护 | `app="金电网安网站防护系统"` | verified | 2026-12-26 |
| imperva-Cloud-Security-Console | 网站云防护 | `app="imperva-Cloud-Security-Console"` | verified | 2026-12-26 |
| 智为信息-CDNDOS | 网站云防护 | `app="智为信息-CDNDOS"` | verified | 2026-12-26 |
| SnapBill-订阅计费系统 | SaaS平台 | `app="SnapBill-订阅计费系统"` | verified | 2026-12-26 |
| Springshare-Web-Server | SaaS平台 | `app="Springshare-Web-Server"` | verified | 2026-12-26 |
| synomia-公司产品 | SaaS平台 | `app="synomia-公司产品"` | verified | 2026-12-26 |
| 江苏省婚姻登记网上预约系统 | SaaS平台 | `app="江苏省婚姻登记网上预约系统"` | verified | 2026-12-26 |
| COLD_BORE-SmartPAD | SaaS平台 | `app="COLD_BORE-SmartPAD"` | verified | 2026-12-26 |
| 中国联通-云安全管理平台 | SaaS平台 | `app="中国联通-云安全管理平台"` | verified | 2026-12-26 |
| BeginDot | SaaS平台 | `app="BeginDot"` | verified | 2026-12-26 |
| SingleComm-分析平台 | SaaS平台 | `app="SingleComm-分析平台"` | verified | 2026-12-26 |
| ADTRAN-TSU100e | 嵌入式服务器 | `app="ADTRAN-TSU100e"` | verified | 2026-12-26 |
| Centile-Embedded-HTTPSd-server | 嵌入式服务器 | `app="Centile-Embedded-HTTPSd-server"` | verified | 2026-12-26 |
| TUM-Spes-2020 | 嵌入式服务器 | `app="TUM-Spes-2020"` | verified | 2026-12-26 |
| KERIO-Embedded-WebServer | 嵌入式服务器 | `app="KERIO-Embedded-WebServer"` | verified | 2026-12-26 |
| Sollae-Embedded-Web | 嵌入式服务器 | `app="Sollae-Embedded-Web"` | verified | 2026-12-26 |
| Pacosoft-Software-RomPager | 嵌入式服务器 | `app="Pacosoft-Software-RomPager"` | verified | 2026-12-26 |
| Allegro-RomPager-Embedded-web | 嵌入式服务器 | `app="Allegro-RomPager-Embedded-web"` | verified | 2026-12-26 |
| 登录房地产数据查询系统 | 房地产行业 | `app="登录房地产数据查询系统"` | verified | 2026-12-26 |
| 优房售楼系统-打造专业售楼系统（SLXT） | 房地产行业 | `app="优房售楼系统-打造专业售楼系统（SLXT）"` | verified | 2026-12-26 |
| 金蝶K/3Wise创新管理平台房地产系统 | 房地产行业 | `app="金蝶K/3Wise创新管理平台房地产系统"` | verified | 2026-12-26 |
| 江汉油田住房公积金综合管理系统 | 房地产行业 | `app="江汉油田住房公积金综合管理系统"` | verified | 2026-12-26 |
| 二手房产评估价格查询系统 | 房地产行业 | `app="二手房产评估价格查询系统"` | verified | 2026-12-26 |
| 住宅价格数据采集系统 | 房地产行业 | `app="住宅价格数据采集系统"` | verified | 2026-12-26 |
| 住房保障管理信息系统 | 房地产行业 | `app="住房保障管理信息系统"` | verified | 2026-12-26 |
| Credex-Alarm-Systems-Jablotron-JA60 | 门禁系统 | `app="Credex-Alarm-Systems-Jablotron-JA60"` | verified | 2026-12-26 |
| Icon-Time-TotalPass | 门禁系统 | `app="Icon-Time-TotalPass"` | verified | 2026-12-26 |
| SSS-Siedle-智能门锁 | 门禁系统 | `app="SSS-Siedle-智能门锁"` | verified | 2026-12-26 |
| ADKFP-门禁出入口综合安防管理平台 | 门禁系统 | `app="ADKFP-门禁出入口综合安防管理平台"` | verified | 2026-12-26 |
| HIRSCH-Enterphone-MESH | 门禁系统 | `app="HIRSCH-Enterphone-MESH"` | verified | 2026-12-26 |
| ZKTECO-ZEM560 | 门禁系统 | `app="ZKTECO-ZEM560"` | verified | 2026-12-26 |
| ZKTECO-ZEM800 | 门禁系统 | `app="ZKTECO-ZEM800"` | verified | 2026-12-26 |
| G-Data-Software-AG | 防病毒 | `app="G-Data-Software-AG"` | verified | 2026-12-26 |
| 360网神私有云杀毒管理系统 | 防病毒 | `app="360网神私有云杀毒管理系统"` | verified | 2026-12-26 |
| 36网神私有云杀毒管理系统V7.0 | 防病毒 | `app="36网神私有云杀毒管理系统V7.0"` | verified | 2026-12-26 |
| Dr.WEB-AntiVirus | 防病毒 | `app="Dr.WEB-AntiVirus"` | verified | 2026-12-26 |
| 奇安信-终端安全管理系统V8.0 | 防病毒 | `app="奇安信-终端安全管理系统V8.0"` | verified | 2026-12-26 |
| 奇安信网神私有云杀毒管理系统 | 防病毒 | `app="奇安信网神私有云杀毒管理系统"` | verified | 2026-12-26 |
| 360网神终端安全管理系统 | 防病毒 | `app="360网神终端安全管理系统"` | verified | 2026-12-26 |
| 交通系统 | 关键信息基础设施 | `app="交通系统"` | verified | 2026-12-26 |
| 城市水源 | 关键信息基础设施 | `app="城市水源"` | verified | 2026-12-26 |
| 急救中心 | 关键信息基础设施 | `app="急救中心"` | verified | 2026-12-26 |
| 机票预订 | 关键信息基础设施 | `app="机票预订"` | verified | 2026-12-26 |
| 水电 | 关键信息基础设施 | `app="水电"` | verified | 2026-12-26 |
| 火电 | 关键信息基础设施 | `app="火电"` | verified | 2026-12-26 |
| 石油石化 | 关键信息基础设施 | `app="石油石化"` | verified | 2026-12-26 |
| 明御数据库审计与风险控制系统 | 数据库审计 | `app="明御数据库审计与风险控制系统"` | verified | 2026-12-26 |
| 数据库审计系统UDAS | 数据库审计 | `app="数据库审计系统UDAS"` | verified | 2026-12-26 |
| 数据库审计与风险控制系统 | 数据库审计 | `app="数据库审计与风险控制系统"` | verified | 2026-12-26 |
| DBSEC-数据库安全评估系统 | 数据库审计 | `app="DBSEC-数据库安全评估系统"` | verified | 2026-12-26 |
| 天融信-TopAudit | 数据库审计 | `app="天融信-TopAudit"` | verified | 2026-12-26 |
| 中安威士-数据库审计系统 | 数据库审计 | `app="中安威士-数据库审计系统"` | verified | 2026-12-26 |
| Oracle-Database-Firewall | 数据库审计 | `app="Oracle-Database-Firewall"` | verified | 2026-12-26 |
| FORESCOUT-ForeScout-Platform | 安全检测平台 | `app="FORESCOUT-ForeScout-Platform"` | verified | 2026-12-26 |
| Vectra-Cognito-Platform | 安全检测平台 | `app="Vectra-Cognito-Platform"` | verified | 2026-12-26 |
| 护卫神.网站安全系统V3.5 | 安全检测平台 | `app="护卫神.网站安全系统V3.5"` | verified | 2026-12-26 |
| 护卫神.网站安全系统Ver-3.51 | 安全检测平台 | `app="护卫神.网站安全系统Ver-3.51"` | verified | 2026-12-26 |
| 护卫神.网站安全系统V4.0 | 安全检测平台 | `app="护卫神.网站安全系统V4.0"` | verified | 2026-12-26 |
| 中科物安-物联网安全检查工具箱 | 安全检测平台 | `app="中科物安-物联网安全检查工具箱"` | verified | 2026-12-26 |
| HummerCloud-HummerRisk | 安全检测平台 | `app="HummerCloud-HummerRisk"` | verified | 2026-12-26 |
| Hibug-免费简单易用的在线bug管理系统 | 问题单管理 | `app="Hibug-免费简单易用的在线bug管理系统"` | verified | 2026-12-26 |
| ITMS问题跟踪和需求管理系统 | 问题单管理 | `app="ITMS问题跟踪和需求管理系统"` | verified | 2026-12-26 |
| ProBIM-BUG管理系统 | 问题单管理 | `app="ProBIM-BUG管理系统"` | verified | 2026-12-26 |
| 任务和BUG管理系统 | 问题单管理 | `app="任务和BUG管理系统"` | verified | 2026-12-26 |
| TIUBug跟踪管理系统 | 问题单管理 | `app="TIUBug跟踪管理系统"` | verified | 2026-12-26 |
| WeiPhone任务bug跟踪管理系统 | 问题单管理 | `app="WeiPhone任务bug跟踪管理系统"` | verified | 2026-12-26 |
| BugDone,bug管理系统 | 问题单管理 | `app="BugDone,bug管理系统"` | verified | 2026-12-26 |
| 万发邮件安全堡邮件系统V3.11.18 | 邮件安全 | `app="万发邮件安全堡邮件系统V3.11.18"` | verified | 2026-12-26 |
| 万发邮件安全堡邮件系统 | 邮件安全 | `app="万发邮件安全堡邮件系统"` | verified | 2026-12-26 |
| HGiga-邮件安全网关 | 邮件安全 | `app="HGiga-邮件安全网关"` | verified | 2026-12-26 |
| eetrust-邮件安全网关 | 邮件安全 | `app="eetrust-邮件安全网关"` | verified | 2026-12-26 |
| 趋势科技邮件安全网关-(IMSA) | 邮件安全 | `app="趋势科技邮件安全网关-(IMSA)"` | verified | 2026-12-26 |
| Terralink-Email-Security | 邮件安全 | `app="Terralink-Email-Security"` | verified | 2026-12-26 |
| OLYM-邮件加密网关 | 邮件安全 | `app="OLYM-邮件加密网关"` | verified | 2026-12-26 |
| TimeLive | 开发模板 | `app="TimeLive"` | verified | 2026-12-26 |
| bucketadmin | 开发模板 | `app="bucketadmin"` | verified | 2026-12-26 |
| Grid_5000-API | 开发模板 | `app="Grid_5000-API"` | verified | 2026-12-26 |
| Winstone | 开发模板 | `app="Winstone"` | verified | 2026-12-26 |
| 信友科技-X-Mis | 开发模板 | `app="信友科技-X-Mis"` | verified | 2026-12-26 |
| Oracle-ADF-Faces | 开发模板 | `app="Oracle-ADF-Faces"` | verified | 2026-12-26 |
| php-PEAR | 开发模板 | `app="php-PEAR"` | verified | 2026-12-26 |
| splunk-Enterprise | 日志分析 | `app="splunk-Enterprise"` | verified | 2026-12-26 |
| AWStats-网站日志分析工具 | 日志分析 | `app="AWStats-网站日志分析工具"` | verified | 2026-12-26 |
| SANGFOR-日志分析管理系统 | 日志分析 | `app="SANGFOR-日志分析管理系统"` | verified | 2026-12-26 |
| Webalizer-Log | 日志分析 | `app="Webalizer-Log"` | verified | 2026-12-26 |
| Grafana_Labs-Loki | 日志分析 | `app="Grafana_Labs-Loki"` | verified | 2026-12-26 |
| 天融信-日志收集与分析系统 | 日志分析 | `app="天融信-日志收集与分析系统"` | verified | 2026-12-26 |
| AWStats-日志分析 | 日志分析 | `app="AWStats-日志分析"` | verified | 2026-12-26 |
| Couchbase-Sync-Gateway | 应用网关 | `app="Couchbase-Sync-Gateway"` | verified | 2026-12-26 |
| HUAWEI-API-Gateway | 应用网关 | `app="HUAWEI-API-Gateway"` | verified | 2026-12-26 |
| Couchbase-Sync-Gateway/1.4-branch/1.3.1 | 应用网关 | `app="Couchbase-Sync-Gateway/1.4-branch/1.3.1"` | verified | 2026-12-26 |
| Couchbase-Sync-Gateway/1.4-branch/HEAD | 应用网关 | `app="Couchbase-Sync-Gateway/1.4-branch/HEAD"` | verified | 2026-12-26 |
| Couchbase-Sync-Gateway/1.2-branch/master | 应用网关 | `app="Couchbase-Sync-Gateway/1.2-branch/master"` | verified | 2026-12-26 |
| Couchbase-Sync-Gateway/2.0-branch/HEAD | 应用网关 | `app="Couchbase-Sync-Gateway/2.0-branch/HEAD"` | verified | 2026-12-26 |
| Oracle-API-Gateway | 应用网关 | `app="Oracle-API-Gateway"` | verified | 2026-12-26 |
| Signiant-Signiant-Manager+Agents | 安全文件传输 | `app="Signiant-Signiant-Manager+Agents"` | verified | 2026-12-26 |
| SRT-CORNERSTONE-MFT | 安全文件传输 | `app="SRT-CORNERSTONE-MFT"` | verified | 2026-12-26 |
| TeamDoc-文档管理系统 | 安全文件传输 | `app="TeamDoc-文档管理系统"` | verified | 2026-12-26 |
| Accellion-SFTP | 安全文件传输 | `app="Accellion-SFTP"` | verified | 2026-12-26 |
| axway-SecureTransport | 安全文件传输 | `app="axway-SecureTransport"` | verified | 2026-12-26 |
| BISCOM-Delivery-Server | 安全文件传输 | `app="BISCOM-Delivery-Server"` | verified | 2026-12-26 |
| Progress-MOVEit | 安全文件传输 | `app="Progress-MOVEit"` | verified | 2026-12-26 |
| RabbitMQ-Exporter | 消息队列 | `app="RabbitMQ-Exporter"` | verified | 2026-12-26 |
| Pulsar-Admin-UI | 消息队列 | `app="Pulsar-Admin-UI"` | verified | 2026-12-26 |
| Pulsar-Admin | 消息队列 | `app="Pulsar-Admin"` | verified | 2026-12-26 |
| RabbitMQ-Management | 消息队列 | `app="RabbitMQ-Management"` | verified | 2026-12-26 |
| KafkaMonitor | 消息队列 | `app="KafkaMonitor"` | verified | 2026-12-26 |
| KafkaOffsetMonitor | 消息队列 | `app="KafkaOffsetMonitor"` | verified | 2026-12-26 |
| ZeroMQ-zmtp | 消息队列 | `app="ZeroMQ-zmtp"` | verified | 2026-12-26 |
| Kafka-Manager | 消息队列 | `app="Kafka-Manager"` | verified | 2026-12-26 |
| amqp | 消息队列 | `app="amqp"` | verified | 2026-12-26 |
| Blue_Coat-SG-S400 | 代理服务器 | `app="Blue_Coat-SG-S400"` | verified | 2026-12-26 |
| Blue_Coat-SG810 | 代理服务器 | `app="Blue_Coat-SG810"` | verified | 2026-12-26 |
| BROADCOM-Blue-Coat-SG210 | 代理服务器 | `app="BROADCOM-Blue-Coat-SG210"` | verified | 2026-12-26 |
| BROADCOM-SG-S500 | 代理服务器 | `app="BROADCOM-SG-S500"` | verified | 2026-12-26 |
| BROADCOM-SG300 | 代理服务器 | `app="BROADCOM-SG300"` | verified | 2026-12-26 |
| BROADCOM-SG600 | 代理服务器 | `app="BROADCOM-SG600"` | verified | 2026-12-26 |
| BROADCOM-SG8100 | 代理服务器 | `app="BROADCOM-SG8100"` | verified | 2026-12-26 |
| adinfinity | 广告联盟 | `app="adinfinity"` | verified | 2026-12-26 |
| Google-AdSense | 广告联盟 | `app="Google-AdSense"` | verified | 2026-12-26 |
| BosClassifieds | 广告联盟 | `app="BosClassifieds"` | verified | 2026-12-26 |
| DUclassified | 广告联盟 | `app="DUclassified"` | verified | 2026-12-26 |
| Open_AdStream | 广告联盟 | `app="Open_AdStream"` | verified | 2026-12-26 |
| Pixel-Ads-Script | 广告联盟 | `app="Pixel-Ads-Script"` | verified | 2026-12-26 |
| doubleclick-ad | 广告联盟 | `app="doubleclick-ad"` | verified | 2026-12-26 |
| Prolexic-DDoS-protected | 抗DDOS | `app="Prolexic-DDoS-protected"` | verified | 2026-12-26 |
| 傲盾-抗拒绝服务系统 | 抗DDOS | `app="傲盾-抗拒绝服务系统"` | verified | 2026-12-26 |
| DDOS攻击主动监测与告警系统 | 抗DDOS | `app="DDOS攻击主动监测与告警系统"` | verified | 2026-12-26 |
| BLOCKDOS-产品 | 抗DDOS | `app="BLOCKDOS-产品"` | verified | 2026-12-26 |
| 启明星辰-天清异常流量检测 | 抗DDOS | `app="启明星辰-天清异常流量检测"` | verified | 2026-12-26 |
| NSFOCUS-ADS | 抗DDOS | `app="NSFOCUS-ADS"` | verified | 2026-12-26 |
| 天融信-异常流量管理与抗拒绝服务系统 | 抗DDOS | `app="天融信-异常流量管理与抗拒绝服务系统"` | verified | 2026-12-26 |
| 天融信安全隔离与信息交换系统-TopRules | 网闸 | `app="天融信安全隔离与信息交换系统-TopRules"` | verified | 2026-12-26 |
| 科博安全隔离与信息交换系统 | 网闸 | `app="科博安全隔离与信息交换系统"` | verified | 2026-12-26 |
| 深信服安全隔离与信息交换系统 | 网闸 | `app="深信服安全隔离与信息交换系统"` | verified | 2026-12-26 |
| 网络安全隔离与信息单向导入系统 | 网闸 | `app="网络安全隔离与信息单向导入系统"` | verified | 2026-12-26 |
| 光单向安全隔离数据自动导入系统 | 网闸 | `app="光单向安全隔离数据自动导入系统"` | verified | 2026-12-26 |
| 金电网安-安全隔离与信息交换系统 | 网闸 | `app="金电网安-安全隔离与信息交换系统"` | verified | 2026-12-26 |
| 天融信-安全隔离与信息交换系统 | 网闸 | `app="天融信-安全隔离与信息交换系统"` | verified | 2026-12-26 |
| 华顺信安-Focii | 网络空间测绘 | `app="华顺信安-Focii"` | verified | 2026-12-26 |
| 华顺信安-网络空间测绘产品 | 网络空间测绘 | `app="华顺信安-网络空间测绘产品"` | verified | 2026-12-26 |
| 华顺信安-网络空间测绘大屏 | 网络空间测绘 | `app="华顺信安-网络空间测绘大屏"` | verified | 2026-12-26 |
| Ultrapower-资产安全核查 | 网络空间测绘 | `app="Ultrapower-资产安全核查"` | verified | 2026-12-26 |
| 华顺信安-FOEYE | 网络空间测绘 | `app="华顺信安-FOEYE"` | verified | 2026-12-26 |
| 华顺信安-FORadar | 网络空间测绘 | `app="华顺信安-FORadar"` | verified | 2026-12-26 |
| spiderfoot | 网络空间测绘 | `app="spiderfoot"` | verified | 2026-12-26 |
| ahrefs-站长平台 | 站长平台 | `app="ahrefs-站长平台"` | verified | 2026-12-26 |
| norton-站长平台 | 站长平台 | `app="norton-站长平台"` | verified | 2026-12-26 |
| pocket-站长平台 | 站长平台 | `app="pocket-站长平台"` | verified | 2026-12-26 |
| Bing-Webmaster-Platform | 站长平台 | `app="Bing-Webmaster-Platform"` | verified | 2026-12-26 |
| COMODO-站长平台 | 站长平台 | `app="COMODO-站长平台"` | verified | 2026-12-26 |
| exoClick-站长平台 | 站长平台 | `app="exoClick-站长平台"` | verified | 2026-12-26 |
| ChinaZ-站长平台 | 站长平台 | `app="ChinaZ-站长平台"` | verified | 2026-12-26 |
| Rogers-Industries-VPN-Router | 工业路由器 | `app="Rogers-Industries-VPN-Router"` | verified | 2026-12-26 |
| Rogers-Industries-Albury-VPN-Router | 工业路由器 | `app="Rogers-Industries-Albury-VPN-Router"` | verified | 2026-12-26 |
| 3G-Industrial-VPN-PRO-2.6.39 | 工业路由器 | `app="3G-Industrial-VPN-PRO-2.6.39"` | verified | 2026-12-26 |
| ADVANTECH-EKI-1654I | 工业路由器 | `app="ADVANTECH-EKI-1654I"` | verified | 2026-12-26 |
| ADVANTECH-EKI-1642WI | 工业路由器 | `app="ADVANTECH-EKI-1642WI"` | verified | 2026-12-26 |
| ADVANTECH-EKI-1642I | 工业路由器 | `app="ADVANTECH-EKI-1642I"` | verified | 2026-12-26 |
| ADVANTECH-ICR-1601W | 工业路由器 | `app="ADVANTECH-ICR-1601W"` | verified | 2026-12-26 |
| Oracle-advanced-support | 帮助系统 | `app="Oracle-advanced-support"` | verified | 2026-12-26 |
| Question2Answer | 帮助系统 | `app="Question2Answer"` | verified | 2026-12-26 |
| Help_Desk_Software-产品 | 帮助系统 | `app="Help_Desk_Software-产品"` | verified | 2026-12-26 |
| DRY_KISS-PHP-Support-Tickets | 帮助系统 | `app="DRY_KISS-PHP-Support-Tickets"` | verified | 2026-12-26 |
| 织碟云-OPMS管理系统 | 帮助系统 | `app="织碟云-OPMS管理系统"` | verified | 2026-12-26 |
| Mibew-Messenger | 帮助系统 | `app="Mibew-Messenger"` | verified | 2026-12-26 |
| Adobe-RoboHelp | 帮助系统 | `app="Adobe-RoboHelp"` | verified | 2026-12-26 |
| Pre-Printing-Press | 数字出版 | `app="Pre-Printing-Press"` | verified | 2026-12-26 |
| Axentra-HipServ | 数字出版 | `app="Axentra-HipServ"` | verified | 2026-12-26 |
| Springer-产品 | 数字出版 | `app="Springer-产品"` | verified | 2026-12-26 |
| Xpaper-全媒体数字报刊 | 数字出版 | `app="Xpaper-全媒体数字报刊"` | verified | 2026-12-26 |
| FOUNder-Apabi数字资源平台 | 数字出版 | `app="FOUNder-Apabi数字资源平台"` | verified | 2026-12-26 |
| RAPID-Browser | 数字出版 | `app="RAPID-Browser"` | verified | 2026-12-26 |
| FOUNDER-全媒体采编系统 | 数字出版 | `app="FOUNDER-全媒体采编系统"` | verified | 2026-12-26 |
| Netskope-Private-Access | 零信任 | `app="Netskope-Private-Access"` | verified | 2026-12-26 |
| Cloudflare-Access | 零信任 | `app="Cloudflare-Access"` | verified | 2026-12-26 |
| Zscaler-Digital-Experience | 零信任 | `app="Zscaler-Digital-Experience"` | verified | 2026-12-26 |
| Zscaler-Secure-Private-Access | 零信任 | `app="Zscaler-Secure-Private-Access"` | verified | 2026-12-26 |
| AsiaInfo-信磐零信任访问控制系统 | 零信任 | `app="AsiaInfo-信磐零信任访问控制系统"` | verified | 2026-12-26 |
| Extreme-Cloud-Universal-ZTNA | 零信任 | `app="Extreme-Cloud-Universal-ZTNA"` | verified | 2026-12-26 |
| Canon-TS8000-series | 扫描仪 | `app="Canon-TS8000-series"` | verified | 2026-12-26 |
| Canon-TS9000-series | 扫描仪 | `app="Canon-TS9000-series"` | verified | 2026-12-26 |
| Canon-TS8230-series | 扫描仪 | `app="Canon-TS8230-series"` | verified | 2026-12-26 |
| HP-ScanJet | 扫描仪 | `app="HP-ScanJet"` | verified | 2026-12-26 |
| brother-ADS-2700W | 扫描仪 | `app="brother-ADS-2700W"` | verified | 2026-12-26 |
| RICOH-ScanSnap-Cloud | 扫描仪 | `app="RICOH-ScanSnap-Cloud"` | verified | 2026-12-26 |
| 防火墙WEB防篡改管理系统 | 防篡改系统 | `app="防火墙WEB防篡改管理系统"` | verified | 2026-12-26 |
| 安恒信息-网站卫士网页防篡改系统 | 防篡改系统 | `app="安恒信息-网站卫士网页防篡改系统"` | verified | 2026-12-26 |
| 蓝盾-WebGuard防篡改 | 防篡改系统 | `app="蓝盾-WebGuard防篡改"` | verified | 2026-12-26 |
| SANGFOR-防篡改系统 | 防篡改系统 | `app="SANGFOR-防篡改系统"` | verified | 2026-12-26 |
| Hillstone-网页防篡改系统 | 防篡改系统 | `app="Hillstone-网页防篡改系统"` | verified | 2026-12-26 |
| 启明星辰-天清WAG防篡改 | 防篡改系统 | `app="启明星辰-天清WAG防篡改"` | verified | 2026-12-26 |
| BenQ-W2000 | 投影仪 | `app="BenQ-W2000"` | verified | 2026-12-26 |
| LG-HU80KA-KR | 投影仪 | `app="LG-HU80KA-KR"` | verified | 2026-12-26 |
| TOSHIBA-MT200 | 投影仪 | `app="TOSHIBA-MT200"` | verified | 2026-12-26 |
| SHARP-XG-C430X | 投影仪 | `app="SHARP-XG-C430X"` | verified | 2026-12-26 |
| SHARP-XG-C435X | 投影仪 | `app="SHARP-XG-C435X"` | verified | 2026-12-26 |
| SHARP-XG-C435X-L | 投影仪 | `app="SHARP-XG-C435X-L"` | verified | 2026-12-26 |
| DeepMetrix-Statistics-Server | 专用设备 | `app="DeepMetrix-Statistics-Server"` | verified | 2026-12-26 |
| ADVA-FSP-150-GE101Pro | 专用设备 | `app="ADVA-FSP-150-GE101Pro"` | verified | 2026-12-26 |
| V_SOL-V1600G0-B | 专用设备 | `app="V_SOL-V1600G0-B"` | verified | 2026-12-26 |
| V_SOL-V1600G1-B | 专用设备 | `app="V_SOL-V1600G1-B"` | verified | 2026-12-26 |
| V_SOL-V1600GxB-Series | 专用设备 | `app="V_SOL-V1600GxB-Series"` | verified | 2026-12-26 |
| MICROCHIP-Datum-TymServe | 专用设备 | `app="MICROCHIP-Datum-TymServe"` | verified | 2026-12-26 |
| vmware-vRealize | docker管理 | `app="vmware-vRealize"` | verified | 2026-12-26 |
| SANGFOR-虚拟化管理平台 | docker管理 | `app="SANGFOR-虚拟化管理平台"` | verified | 2026-12-26 |
| Fly.io-docker-server | docker管理 | `app="Fly.io-docker-server"` | verified | 2026-12-26 |
| RANCHER-容器管理 | docker管理 | `app="RANCHER-容器管理"` | verified | 2026-12-26 |
| Dockge | docker管理 | `app="Dockge"` | verified | 2026-12-26 |
| 友言（uyan） | 分享模块 | `app="友言（uyan）"` | verified | 2026-12-26 |
| hellobar | 分享模块 | `app="hellobar"` | verified | 2026-12-26 |
| joomla-facebook | 分享模块 | `app="joomla-facebook"` | verified | 2026-12-26 |
| Oracle-addthis | 分享模块 | `app="Oracle-addthis"` | verified | 2026-12-26 |
| Baidu-分享 | 分享模块 | `app="Baidu-分享"` | verified | 2026-12-26 |
| 东软-NetEye安全隔离与信息传输系统 | 物理隔离 | `app="东软-NetEye安全隔离与信息传输系统"` | verified | 2026-12-26 |
| 合众数据-外网安全数据交换系统 | 物理隔离 | `app="合众数据-外网安全数据交换系统"` | verified | 2026-12-26 |
| Westone-中华卫士安全隔离与交换系统 | 物理隔离 | `app="Westone-中华卫士安全隔离与交换系统"` | verified | 2026-12-26 |
| 信大捷安—密钥管理系统 | 加密产品 | `app="信大捷安—密钥管理系统"` | verified | 2026-12-26 |
| 密钥管理系统 | 加密产品 | `app="密钥管理系统"` | verified | 2026-12-26 |
| 加密管理平台 | 加密产品 | `app="加密管理平台"` | verified | 2026-12-26 |
| eset-Endpoint-Encryption-Server | 加密产品 | `app="eset-Endpoint-Encryption-Server"` | verified | 2026-12-26 |
| Symantec-Encryption-Server | 加密产品 | `app="Symantec-Encryption-Server"` | verified | 2026-12-26 |
| OpenBao | 加密产品 | `app="OpenBao"` | verified | 2026-12-26 |
| Panasonic-UF-7100 | 传真 | `app="Panasonic-UF-7100"` | verified | 2026-12-26 |
| AVANTFAX-ICTFax | 传真 | `app="AVANTFAX-ICTFax"` | verified | 2026-12-26 |
| Issabel-PBX | PBX | `app="Issabel-PBX"` | verified | 2026-12-26 |
| 石化盈科-风险分析系统 | 石油行业 | `app="石化盈科-风险分析系统"` | verified | 2026-12-26 |
| HIKVISION-人脸分析系统 | 指纹识别 | `app="HIKVISION-人脸分析系统"` | verified | 2026-12-26 |
| PHP大马 | 后门 | `app="PHP大马"` | verified | 2026-12-26 |

CLI: `fofamap rules --rule-categories` → `fofamap rules --rule-category 工业控制` / `fofamap rules -k Spring` / `fofamap rules --rule-category 高危漏洞`.

MCP: `fofa_rules(keyword="Spring", limit=20)` / `fofa_rules(category="工业控制", limit=20)` / `fofa_rules(keyword="PHP2Shell")`. Use the returned query verbatim, request only the relevant slice, and do not paste the whole library into model context.

[规则快照 / Snapshot](data/fofa-rules-20261226.json) · [Windows 安装](INSTALL_WINDOWS.md) · [README](../README.md#recipes)
