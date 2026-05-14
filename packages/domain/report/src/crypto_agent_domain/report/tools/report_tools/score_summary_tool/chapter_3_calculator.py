"""
第三章计算器

专门用于计算第三章的各种指标和数据
"""
from typing import Dict, Any


def calculate_chapter_3_data(all_data: Dict[str, Any]) -> Dict[str, Any]:
    """
    计算第三章数据
    当前实现：计算 3.1.3 不适用指标
    
    基于 5.2 表 5-2 的结果，精确识别不适用列字段值为 1 的测评单元
    后续可扩展支持第三章的其他计算需求
    """
    var_5_2 = all_data.get("section_5_2", {}).get("var_5_2_table_1", {})
    
    # 定义每个层面的不适用列字段映射
    # 格式：(层面 key, 层面中文名，[(字段名，指标名称，指标描述), ...])
    LAYER_MAPPING = {
        'physical_environment': ('物理和环境安全', [
            ('v4', '身份鉴别', '8.1a) 宜采用密码技术进行物理访问身份鉴别，保证重要区域进入人员身份的真实性'),
            ('v9', '电子门禁记录数据存储完整性', '8.1b) 宜采用密码技术保证电子门禁系统进出记录数据的存储完整性'),
            ('v14', '视频监控记录数据存储完整性', '8.1c) 宜采用密码技术保证视频监控音像记录数据的存储完整性')
        ]),
        'network_communications': ('网络和通信安全', [
            ('v4', '身份鉴别', '8.2a) 应采用密码技术对通信实体进行身份鉴别，保证通信实体身份的真实性'),
            ('v9', '通信数据完整性', '8.2b) 宜采用密码技术保证通信过程中数据的完整性'),
            ('v14', '通信过程中重要数据的机密性', '8.2c) 应采用密码技术保证通信过程中重要数据的机密性'),
            ('v19', '网络边界访问控制信息的完整性', '8.2d) 宜采用密码技术保证网络边界访问控制信息的完整性'),
            ('v24', '安全接入认证', '8.2e) 可采用密码技术对从外部连接到内部网络的设备进行接入认证，确保接入的设备身份真实性')
        ]),
        'devices_computing': ('设备和计算安全', [
            ('v4', '身份鉴别', '8.3a) 应采用密码技术对登录设备的用户进行身份鉴别，保证用户身份的真实性'),
            ('v9', '远程管理通道安全', '8.3b) 远程管理设备时，应采用密码技术建立安全的信息传输通道'),
            ('v14', '系统资源访问控制信息完整性', '8.3c) 宜采用密码技术保证系统资源访问控制信息的完整性'),
            ('v19', '重要信息资源安全标记完整性', '8.3d) 宜采用密码技术保证设备中的重要信息资源安全标记的完整性'),
            ('v24', '日志记录完整性', '8.3e) 宜采用密码技术保证日志记录的完整性'),
            ('v29', '重要可执行程序完整性、重要可执行程序来源真实性', '8.3f) 宜采用密码技术对重要可执行程序进行完整性保护，并对其来源进行真实性验证')
        ]),
        'applications_data': ('应用和数据安全', [
            ('v4', '身份鉴别', '8.4a) 应采用密码技术对登录用户进行身份鉴别，保证应用系统用户身份的真实性'),
            ('v9', '访问控制信息完整性', '8.4b) 宜采用密码技术保证信息系统应用的访问控制信息的完整性'),
            ('v14', '重要信息资源安全标记完整性', '8.4c) 宜采用密码技术保证信息系统应用的重要信息资源安全标记的完整性'),
            ('v19', '重要数据传输机密性', '8.4d) 应采用密码技术保证信息系统应用的重要数据在传输过程中的机密性'),
            ('v24', '重要数据存储机密性', '8.4e) 应采用密码技术保证信息系统应用的重要数据在存储过程中的机密性'),
            ('v29', '重要数据传输完整性', '8.4f) 宜采用密码技术保证信息系统应用的重要数据在传输过程中的完整性'),
            ('v34', '重要数据存储完整性', '8.4g) 宜采用密码技术保证信息系统应用的重要数据在存储过程中的完整性'),
            ('v39', '不可否认性', '8.4h) 在可能涉及法律责任认定的应用中，宜采用密码技术提供数据原发证据和数据接收证据，实现数据原发行为的不可否认性和数据接收行为的不可否认性。')
        ]),
        'management_system': ('管理制度', [
            ('v4', '具备密码应用安全管理制度', '8.5a) 应具备密码应用安全管理制度，包括密码人员管理、密钥管理、建设运行、应急处置、密码软硬件及介质管理等制度'),
            ('v9', '密钥管理规则', '8.5b) 应根据密码应用方案建立相应密钥管理规则'),
            ('v14', '建立操作规程', '8.5c) 应对管理人员或操作人员执行的日常管理操作建立操作规程'),
            ('v19', '定期修订安全管理制度', '8.5d) 应定期对密码应用安全管理制度和操作规程的合理性和适用性进行论证和审定，对存在不足或需要改进之处进行修订'),
            ('v24', '明确管理制度发布流程', '8.5e) 应明确相关密码应用安全管理制度和操作规程的发布流程并进行版本控制'),
            ('v29', '制度执行过程记录留存', '8.5f) 应具有密码应用操作规程的相关执行记录并妥善保存')
        ]),
        'personnal_management': ('人员管理', [
            ('v4', '了解并遵守密码相关法律法规和密码管理制度', '8.6a) 相关人员应了解并遵守密码相关法律法规、密码应用安全管理制度'),
            ('v9', '建立密码应用岗位责任制度', '8.6b) 应建立密码应用岗位责任制度，明确各岗位在安全系统中的职责和权限'),
            ('v14', '建立上岗人员培训制度', '8.6c) 应建立上岗人员培训制度，对于涉及密码的操作和管理的人员进行专门培训'),
            ('v19', '定期进行安全岗位人员考核', '8.6d) 应定期对密码应用安全岗位人员进行考核'),
            ('v24', '建立关键岗位人员保密制度和调离制度', '8.6e) 应建立关键人员保密制度和调离制度，签订保密合同')
        ]),
        'construction_operations': ('建设运行', [
            ('v4', '制定密码应用方案', '8.7a) 应依据密码相关标准和密码应用需求，制定密码应用方案'),
            ('v9', '制定密钥安全管理策略', '8.7b) 应根据密码应用方案，确定系统涉及的密钥种类、体系及其生存周期环节'),
            ('v14', '制定实施方案', '8.7c) 应按照应用方案实施建设'),
            ('v19', '投入运行前进行密码应用安全性评估', '8.7d) 投入运行前应进行密码应用安全性评估，评估通过后系统方可正式运行'),
            ('v24', '定期开展密码应用安全性评估及攻防对抗演习', '8.7e) 在运行过程中，应严格执行既定的密码应用安全管理制度，应定期开展密码应用安全性评估及攻防对抗演习')
        ]),
        'emergency_response': ('应急处置', [
            ('v4', '应急策略', '8.8a) 应制定密码应用应急策略，做好应急资源准备'),
            ('v9', '事件处置', '8.8b) 事件发生后，应及时向信息系统主管部门进行报告'),
            ('v14', '向有关主管部门上报处置情况', '8.8c) 事件处置完成后，应及时向信息系统主管部门及归属的密码管理部门报告事件发生情况及处置情况')
        ])
    }
    
    # 从附录 A 中提取不适用原因
    def extract_reason_from_appendix(layer_key: str, metric_name: str) -> str:
        """从附录 A 中提取不适用原因
        
        匹配逻辑：
        1. 根据层面（layer_key）找到对应的附录 A ID
        2. 在附录 A 中查找对应的测评单元（metric_name）
        3. 如果找到，则从 v1 中提取原因
        4. 如果找不到，使用默认原因
        """
        # 1. 层面到附录 A 的映射
        appendix_mapping = {
            'physical_environment': 'appendix_a_1',
            'network_communications': 'appendix_a_2',
            'devices_computing': 'appendix_a_3',
            'applications_data': 'appendix_a_4',
            'management_system': 'appendix_a_5',
            'personnal_management': 'appendix_a_6',
            'construction_operations': 'appendix_a_7',
            'emergency_response': 'appendix_a_8'
        }
        
        appendix_key = appendix_mapping.get(layer_key)
        if not appendix_key:
            return "被测系统无相关需求，故该测评指标不适用。"
        
        appendix_data = all_data.get(appendix_key, {})
        
        # 2. 提取附录 A 中的表格数据
        appendix_table = None
        for table_key, table_data in appendix_data.items():
            if table_key.startswith('var_A_') and isinstance(table_data, dict):
                appendix_table = table_data
                break
        
        if not appendix_table:
            return "被测系统无相关需求，故该测评指标不适用。"
        
        # 3. 定义测评单元名称到附录 A 单元 key 的映射
        metric_to_unit_mapping = {
            # 物理和环境安全
            '身份鉴别': 'identity',
            '电子门禁记录数据存储完整性': 'access_integrity',
            '视频监控记录数据存储完整性': 'surveillance_integrity',
            
            # 网络和通信安全
            '身份鉴别': 'identity',
            '通信数据完整性': 'comm_integrity',
            '通信过程中重要数据的机密性': 'data_confidentiality',
            '网络边界访问控制信息的完整性': 'nac_integrity',
            '安全接入认证': 'access_auth',
            
            # 设备和计算安全
            '身份鉴别': 'identity',
            '远程管理通道安全': 'channel_sercurity',
            '系统资源访问控制信息完整性': 'information_integrity',
            '重要信息资源安全标记完整性': 'label_integrity',
            '日志记录完整性': 'log_integrity',
            '重要可执行程序完整性、重要可执行程序来源真实性': 'program_integrity',
            
            # 应用和数据安全
            '身份鉴别': 'identity',
            '访问控制信息完整性': 'control_integrity',
            '重要信息资源安全标记完整性': 'label_integrity',
            '重要数据传输机密性': 'transmission_confidentiality',
            '重要数据存储机密性': 'storage_confidentiality',
            '重要数据传输完整性': 'transmission_integrity',
            '重要数据存储完整性': 'storage_integrity',
            '不可否认性': 'non_repudiation',
            
            # 管理制度
            '具备密码应用安全管理制度': 'security_management',
            '密钥管理规则': 'key_management',
            '建立操作规程': 'operate_procedure',
            '定期修订安全管理制度': 'revision_policy',
            '明确管理制度发布流程': 'release_process',
            '制度执行过程记录留存': 'record_retention',
            
            # 人员管理
            '了解并遵守密码相关法律法规和密码管理制度': 'understand_system',
            '建立密码应用岗位责任制度': 'job_responsibility',
            '建立上岗人员培训制度': 'train_evaluation',
            '定期进行安全岗位人员考核': 'personnel_evaluation',
            '建立关键岗位人员保密制度和调离制度': 'confidentiality_departure',
            
            # 建设运行
            '制定密码应用方案': 'application_plan',
            '制定密钥安全管理策略': 'management_strategy',
            '制定实施方案': 'implementation_plan',
            '投入运行前进行密码应用安全性评估': 'security_assessment',
            '定期开展密码应用安全性评估及攻防对抗演习': 'attack_defense',
            
            # 应急处置
            '应急策略': 'emergency_strategy',
            '事件处置': 'incident_handle',
            '向有关主管部门上报处置情况': 'report_situation'
        }
        
        # 4. 根据测评单元名称查找对应的附录 A 单元
        unit_key = metric_to_unit_mapping.get(metric_name)
        if not unit_key:
            # 如果找不到精确匹配，尝试模糊匹配
            for key, value in metric_to_unit_mapping.items():
                if key in metric_name or metric_name in key:
                    unit_key = value
                    break
        
        if unit_key:
            unit_data = appendix_table.get(unit_key)
            if isinstance(unit_data, dict):
                # 检查是否是技术附录（有rooms列表）
                rooms = unit_data.get('rooms')
                if isinstance(rooms, list):
                    # 技术附录（A.1~A.4）的处理方式
                    for room in rooms:
                        if isinstance(room, dict):
                            # 直接提取不适用原因（表5-2已确认是不适用项）
                            reason = room.get('v1', '')
                            if reason:
                                return reason
                else:
                    # 管理附录（A.5~A.8）的处理方式
                    # 直接提取不适用原因（表5-2已确认是不适用项）
                    reason = unit_data.get('v1', '')
                    if reason:
                        return reason
        
        # 默认原因
        default_reasons = {
            '电子门禁记录数据存储完整性': '被测系统无电子门禁记录数据存储需求，故该测评指标不适用。',
            '视频监控记录数据存储完整性': '被测系统无视频监控记录数据存储需求，故该测评指标不适用。',
            '安全接入认证': '被测系统无安全接入需求，故该测评指标不适用。',
            '重要信息资源安全标记完整性': '被测系统各类设备无重要信息资源安全标记功能，故不适用。',
            '重要可执行程序完整性、重要可执行程序来源真实性': '被测系统无重要可执行程序完整性保护需求，故不适用。',
            '不可否认性': '被测系统业务流程中不涉及电子签名、电子印章或时间戳，故该测评指标不适用。',
            '具备密码应用安全管理制度': '被测系统未建立密码应用安全管理制度，故该测评指标不适用。',
            '了解并遵守密码相关法律法规和密码管理制度': '被测系统未建立密码应用安全管理制度，故该测评指标不适用。',
            '应急策略': '被测系统未制定密码应用应急策略，故该测评指标不适用。'
        }
        return default_reasons.get(metric_name, '被测系统无相关需求，故该测评指标不适用。')
    
    # 遍历所有层面，找出不适用项
    rooms = []
    for layer_key, (layer_name, metrics) in LAYER_MAPPING.items():
        layer_data = var_5_2.get(layer_key, {})
        layer_rooms = layer_data.get('rooms', [{}])
        room_data = layer_rooms[0] if layer_rooms else {}
        
        for field, metric_name, metric_desc in metrics:
            # 关键：严格检查字段值是否精确等于 1
            if room_data.get(field) == 1:
                # 从附录 A 中提取不适用原因
                reason = extract_reason_from_appendix(layer_key, metric_name)
                rooms.append({
                    'name': layer_name,
                    'v1': metric_name,
                    'v2': metric_desc,
                    'v3': reason
                })
    
    return {
        'var_3_1_3_table_1': {
            'rooms': rooms,
            'total_v1': f"{len(rooms)}项"
        }
    }
