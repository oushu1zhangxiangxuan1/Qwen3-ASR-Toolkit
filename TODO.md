## 日志
1. 所有print的都改为日志
2. 支持配置日志文件路径，并有默认路径，探测并创建路径
3. 把Exception的traceback打印到日志中
4. 支持配置日志级别
5. 默认日志路径设置到启动文件绝对路径的父路径下的logs
6. jsar requests请求前打印jasr_api_url

## docker
1. 远端测试改为uv安装， 但不安装本地包；重新build、测试
2. 远端修改同步到本地
3. 本地重新build测试
4. dockerfile 和 compose文件支持智能识别、指定架构，镜像名称使用arm64/amd64_yyyymmdd
5. deplopy.sh、validate.sh 去掉NGINX、Redis、监控、ssl相关逻辑，其它保持正常
6. deplopy.sh、validate.sh 中 docker-compose 命令统一改为 docker compose ， 同时不在check_command docker-compose

## 安全
1. Nginx转发是是否支持给接口加API_KEY
    如果支持，安装并启动；同时避免端口被扫描
2. 如果不支持，那么在代码层面加key