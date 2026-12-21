"""赛博朋克的 24 单位图标母版。仅保存自绘图形，原生图标通过短特征匹配。"""

import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote
from xml.etree import ElementTree as ET

ICE, CYAN, LIME, GOLD, RED, STEEL = '#b5e5ec', '#59e4f2', '#67e4b6', '#f9ed54', '#ff6376', '#91adb9'
INK = '#0a1319'
ART, NAMES, FAMILIES, SECTIONS = {}, {}, {}, {}


def line(d, color=ICE, w=2, cap='butt'):
    return f"<path d='{d}' fill='none' stroke='{color}' stroke-width='{w}' stroke-linecap='{cap}' stroke-linejoin='round'/>"


def fill(d, color=CYAN):
    return f"<path d='{d}' fill='{color}' fill-rule='evenodd'/>"


def disc(x, y, r, c=CYAN):
    return f"<circle cx='{x}' cy='{y}' r='{r}' fill='{c}'/>"


def ring(x, y, r, c=ICE, w=2):
    return f"<circle cx='{x}' cy='{y}' r='{r}' stroke='{c}' stroke-width='{w}' fill='none'/>"


def gem(x, y, r, c=GOLD):
    return fill(f'M{x-r} {y}l{r} -{r} {r} {r} -{r} {r}Z',c)


def flip(g):
    return "<g transform='translate(24 0) scale(-1 1)'>"+g+"</g>"


def put(key, label, glyph, sources=''):
    assert key not in ART
    ART[key], NAMES[key], SECTIONS[key] = glyph, label, section
    for source in sources.split():
        assert source not in FAMILIES, source
        FAMILIES[source] = key

# 用不同的路径拓扑表达状态。窄栏里隐藏颜色时仍能分清断开、合流和草稿。
section = 'Git'
spine = line('M5.5 7.5V16.5',ICE,2.15)+ring(5.5,5,2.65)+ring(5.5,19,2.65)
tip = fill('M9.7 5.5 15.3 1v9Z',LIME)
elbow = line('M14 5.5Q19 5.5 19 10.5V12',LIME,2.25)+tip
put('prOpen','待合并',spine+elbow+line('M19 11.6V16.5',LIME,2.25)+ring(19,19,2.65,LIME),'pull-request-open')
put('prDraft','草稿',spine+line('M18.5 7.6V10.4M18.5 12.5V15.5',STEEL,2.5)+ring(18.5,19,2.65,STEEL)+gem(18.5,4.2,2.55,GOLD),'request-draft')
put('prClosed','已关闭',spine+ring(18,19,2.65,RED)+line('M18 16.5V12.5M14.2 2.25 21.8 9.85M21.8 2.25 14.2 9.85',RED,2.5),'pull-request-closed')
put('prMerged','已合并',line('M5.5 7V17',ICE,2.2)+line('M18.7 15.7C18.7 10 9.1 14.2 6.5 6.3',CYAN,2.4)+ring(5.5,19,2.6)+ring(18.7,18,2.75,CYAN)+gem(5.5,5,4.7)+gem(5.5,5,1.55,INK),'pull-request-merged')
put('prPlus','开放请求',spine+elbow+line('M18.4 13V22M13.9 17.5H22.9',GOLD,2.3))
# 实时检查徽标由应用绘制，在右下角留出原有位置。
put('prChecks','检查状态',spine+elbow.replace(LIME,CYAN))
put('branch','分支',line('M5.5 7V17',ICE,2.1)+line('M5.5 17C7 10.9 18.5 14.4 18.5 7.3',CYAN,2.4)+ring(5.5,5,2.65)+ring(5.5,19,2.65)+gem(18.5,5.5,4.5,CYAN)+gem(18.5,5.5,1.45,INK),'branch')
put('fork','创建分支',line('M1.5 12H6.5C12.5 12 10 5.5 17 5.5',CYAN,2.3)+line('M6.5 12C12.5 12 10 18.5 17 18.5',ICE,2.3)+fill('M15 1.5 22.5 5.5 15 9.5Z')+fill('M15 14.5 22.5 18.5 15 22.5Z',ICE),'arrow-branch')
put('commit','提交',line('M.7 12H6M18 12H23.3',ICE,2.4)+ring(12,12,6.3,CYAN,2.15)+gem(12,12,3.1),'commit-simple')
put('compare','对比',line('M5 15.5V10Q5 6 9 6H11',ICE,2.15)+ring(5,18,2.6)+fill('M9 2 14.5 6 9 10Z',ICE)+line('M19 8.5V14Q19 18 15 18H13',CYAN,2.15)+ring(19,6,2.6,CYAN)+fill('M15 14 9.5 18 15 22Z'),'compare')
put('route','节点路径',line('M6.7 5H16Q22 5 22 8.5T16 12H8Q2 12 2 15.5T8 19H16',ICE)+ring(4.5,5,2.7,CYAN)+gem(18.8,19,4,GOLD),'node-to-node-path')
put('repo','项目分支',line('M10 20H2V5H9L12 8H21V10M2 10H10',STEEL)+line('M14 12V21C14 17 21 18 21 14',CYAN,2.1)+disc(14,12,2,CYAN)+disc(14,21,2,CYAN)+gem(21,13.6,2.55,GOLD),'folder-badge-branch')

# 通讯。弧形外壳的开口和独立信号尾指示收发方向，中心保留给动作。
section = '通讯'
shell = line('M11 3C2 3 0 13 5 17.5M13 21C22 21 24 11 19 6.5',ICE,2.3)


def center(g):
    return "<g transform='translate(0 .85)'>"+g+"</g>"
tail = fill('M4.6 14.7 2.35 22.45 11 18.85Z',CYAN)
channel = shell+line('M8 21.5 9 19.25',CYAN,2.55)+line('M16 2.5 15 4.75',RED,2.7)
audio = fill('M6.65 13.75 8 8.75H10.45L9.1 13.75ZM10 15.6 12.35 7H14.8L12.45 15.6ZM14.45 13.75 15.8 8.75H18.25L16.9 13.75Z',CYAN)
words = line('M6.5 9H17.5M6.5 13.5H14.25',CYAN,2.2)
add = line('M12 6.4V15.8M7.3 11.1H16.7',CYAN,2.45)
confirm = line('M6.8 10.85 10.6 14.7 17.6 7.5',LIME,2.55)
interrupted = line('M5 17.5Q3 15.5 3 12M3.5 9.3Q4.5 6 7.2 4.2M10 3H12M19 6.5Q21 8.5 21 12M20.5 14.7Q19.5 18 16.8 19.8M14 21H12',STEEL,2.15)
audio,words,add,confirm = map(center,(audio,words,add,confirm))
put('chat','侧边聊天',channel+audio,'chat-bubble')
put('out','发出消息',flip(channel)+audio,'chat-bubble-right')
put('chatFull','当前会话',disc(12,12,10.25,CYAN)+audio.replace(CYAN,INK),'chat-bubble-fill')
put('chatDone','已确认',channel+confirm,'chat-bubble-checkmark')
put('chatPending','等待确认',interrupted+confirm,'chat-bubble-checkmark-dashed')
put('chatTemp','临时对话',interrupted+audio,'chat-bubble-dashed')
put('typing','输入中',channel+''.join(disc(x,12,1.55,CYAN) for x in [7.2,12,16.8]),'chat-bubble-ellipsis')
put('sideAdd','新侧边聊天',flip(channel)+add,'plus-chat-bubble-right chat-bubble-right-plus')
put('chatAdd','新增聊天',channel+add,'chat-bubble-plus plus-chat-bubble')
put('report','反馈',channel+words,'chat-bubble-rounded-rectangle-text chat-bubble-text text-bubble text-chat-bubble')
put('reportAdd','添加反馈',line('M8.7 19.2A9.65 8.45 0 1 1 21 11',ICE,2.25)+tail+line('M6 8H16M6 12H12',ICE)+line('M17.8 12.6V22.6M12.8 17.6H22.8',CYAN,2.4),'chat-bubble-rounded-rectangle-text-badge-plus')
put('chatAsk','提问',channel+line('M9 9.9C9 6.4 15.5 6.4 15.5 9.5Q15.5 11.1 12 12.6V13.9',CYAN,2.15)+disc(12,16.6,1.3),'chat-bubble-questionmark')
put('chatBot','智能助手',channel+fill('M6 9.1H18V15H6ZM8.7 10.9V13.2H11V10.9ZM13.15 10.9V13.2H15.45V10.9Z',CYAN),'chat-bubble-agent')
pair = line('M4.4 15A8 7 0 1 1 8 16.6M19.1 8.4Q25.5 14.1 19.7 18.6L20.7 22 16.4 20.35Q12 21.2 9.6 19.8',ICE,2.05)+fill('M4.3 13 2 19.5 9.8 16Z')
put('threads','对话列表',pair+line('M6 9.9H14',CYAN,2.35),'chat-bubble-on-chat-bubble')
put('groupChat','群组会话',pair+disc(7.5,9.9,1.5)+disc(12.4,9.9,1.5),'chat-bubbles-on-bubble')
put('editChat','编写消息',line('M21.3 11A9.65 8.8 0 1 1 13 2.25',ICE,2.2)+tail+fill('M9.5 14 10.5 10 17.6 2.9 20.7 6 13.6 13ZM18.8 1.7 20.2 .3 23.3 3.4 21.9 4.8Z'),'pencil-and-chat-bubble')
put('historyChat','历史会话',line('M2.5 11A9.7 8.9 0 1 0 5.3 5',ICE,2.1)+fill('M1.2 1.3V8.4L8.3 7.4Z')+flip(tail)+line('M12 5.8V11L16.5 13.2',CYAN,2.1),'arrow-chat-bubble-rotate-counterclockwise')


# 工作区按交互语义绘制。只用一种墨色的动作由 CSS 遮罩继承按钮颜色。
section = '工作区'
put('pen','新聊天',line('M12 3.5H8C4.8 3.5 3 5.3 3 8.5V16A4 4 0 0 0 7 20H19',ICE,2.2)+fill('M7 16 8.1 11.9 16.7 3.3 20.4 7 11.8 15.6ZM18 2 19.8 .2 23.5 3.9 21.7 5.7Z',ICE),'square-and-pencil')
put('edit','重命名',fill('M2.4 20.9 3.5 15.7 15.8 3.4 20 7.6 7.7 19.9ZM17 2.2 19 .2 23.2 4.4 21.2 6.4Z',ICE)+line('M12 20H22'),'pencil')
put('editFull','编辑中',fill('M1 22.7 2.4 15.9 15.7 2.6 21 7.9 7.7 21.2ZM17.1 1.2 18.3 0 23.6 5.3 22.4 6.5Z',ICE),'pencil-fill')
put('clock','定时任务',line('M12 2.5A9.5 9.5 0 1 0 21.5 12M12 6V12L7.8 14.9',ICE,2.25)+line('M16 3.25 15.1 5.7M20.4 6.9 18.3 8.3',CYAN,2.6),'clock')
put('history','历史记录',line('M3.3 8A9.5 9.5 0 1 1 3.6 16M12 6V12L16 14.2',ICE,2.2)+fill('M1 2V10L9 9Z',ICE),'clock-arrow-rotate-counterclockwise arrow-rotate-counterclockwise-clock')
put('filter','筛选',line('M1.8 5H22.2M4.8 11.2H19.2M8.5 17.4H15.5',ICE,2.2),'filter')
put('sliders','调节',line('M2 6H8M13 6H22M2 18H11M16 18H22',ICE,2.1)+ring(10.5,6,2.7)+ring(13.5,18,2.7),'sliders')
put('search','搜索',line('M10 2A8 8 0 1 0 18 10M15.8 15.8 22 22M13.5 2.8 16.8 6.1',ICE,2.4),'magnifying-glass-lg magnifying-glass-md')
put('plugin','插件',line('M7 2V7M17 2V7M12 17V22',ICE,2.25)+fill('M2 6H22V9H19.6V11A7.6 7.6 0 0 1 4.4 11V9H2ZM8 10H16V12H8Z',ICE),'plugin')
put('more','更多',ring(6,6,3.5)+ring(18,18,3.5)+fill('M14.6 2.6H21.4V9.4H14.6ZM2.6 14.6H9.4V21.4H2.6Z',ICE),'circle-grid-2x2')
put('apps','应用',line('M2 3H9V10H2ZM2 15H9V22H2ZM15 15H22V22H15Z')+gem(18,6,5,CYAN),'apps square-grid-2x2')
put('space','资料空间',line('M2 15 12 20 22 15M2 10 12 15 22 10',ICE,2)+fill('M1 6 12 1 23 6 12 11Z',ICE),'space layers')
put('folder','文件夹',line('M2 18.8V5.1Q2 4 3 4H9L12.2 7H22V16.9Q22 20 19 20H2V18.8M2 9.75H14',ICE,2.1)+line('M16 9.75H21',ICE,2.1),'folder')
put('folderOpen','打开文件夹',line('M2 17V4H9L12 7H20V9M2 20H19L22.5 11H5.5Z'),'folder-open')
folderBack=line('M9 20H2V4H9L12 7H21V10M2 10H11')
put('move','移至项目',folderBack+line('M10 16H21M16 11 21 16 16 21',ICE,2.4),'folder-badge-arrow-right')
put('folderPlus','添加项目',folderBack+line('M11 16.5H22M16.5 11V22',ICE,2.4),'folder-badge-plus')
put('folderCheck','项目已选',folderBack+line('M10 16 14.7 20.7 22.4 12',LIME,2.6),'folder-badge-checkmark')
put('folderDelete','移除项目',folderBack+line('M12 12 21 21M21 12 12 21',RED,2.35),'folder-badge-xmark')
put('pin','置顶',line('M2 22 8 16M10.5 5.7 18.3 13.5M6.3 10 13 3 21 11 14 18 14 21 3 10Z'),'pin')
put('pinned','取消置顶',fill('M2 10H6L13.4 2.4 21.6 10.6 14 18V22ZM2 22 4 17 6.8 14.2 9.8 17.2 7 20Z',ICE),'pin-fill')
put('archive','归档',line('M2 3.5H22V8H2ZM4 8V20H20V8M8 12H16',ICE,2.2),'archive')
put('share','分享',line('M3 12V20H21V12M12 15V3M6.5 8.5 12 3 17.5 8.5',ICE,2.25),'arrow-up-open-base')
put('download','下载',line('M3 13V21H21V13M12 2V16M6.5 10.5 12 16 17.5 10.5',ICE,2.3),'arrow-down-open-base')
put('copy','复制',line('M2.6 8.5H15.5V21.4H2.6ZM8 5V2.6H21.4V16H19',ICE,2.2),'square-on-square document-on-document')
put('link','链接',line('M7 11 4.2 13.8A4.3 4.3 0 0 0 10.3 19.9L13 17.2M11 6.8 13.7 4.1A4.3 4.3 0 0 1 19.8 10.2L17 13M8 16 16 8',ICE,2.5),'link')
put('open','外部打开',line('M10 4H3V21H20V14M9 15 21 3M12 3H21V12',ICE,2.2),'open-link square-and-arrow-up-right')
put('file','文件',line('M15 2.5H4V21.5H20V7.5ZM14.5 3V8H20M7 13H17M7 17H13'),'document document-text text-document')
put('terminal','终端',line('M2 6 8.5 12 2 18M11 18H22',ICE,2.65),'terminal')
put('code','代码',line('M7 6 1.6 12 7 18M17 6 22.4 12 17 18M14.4 3 9.6 21',ICE,2.35),'code')
put('bugs','问题追踪',line('M6 10Q6 7 12 7T18 10V15A6 6 0 1 1 6 15ZM12 11V20M2 13H6M18 13H22M2 6 6 10M2 21 6 17M22 6 18 10M22 21 18 17')+line('M8.5 4Q12 .9 15.5 4',RED,2.75),'ladybug')
put('command','快捷键',line('M3 5H21V19H3ZM7 15H17M6 9H8M11 9H13M16 9H18'),'keyboard')
put('dots','更多操作',fill('M.5 14.4 2.6 9.6H7.6L5.5 14.4ZM8.5 14.4 10.6 9.6H15.6L13.5 14.4ZM16.5 14.4 18.6 9.6H23.6L21.5 14.4Z',ICE),'ellipsis-horizontal')
put('trash','删除',line('M2 5.5H22M5 6 6 21H18L19 6M9 2.4H15M10 9V17M14 9V17',ICE,2.2),'trash')
put('summary','摘要',line('M9 5H22M9 12H19M9 19H16',ICE,2.15)+''.join(gem(4,y,2.6,ICE) for y in (5,12,19)),'summary list-bullet list-bulletpoint list-circle')
put('checklist','任务清单',line('M11 6H22M11 17H22M1 5 4 8 8 3M1 16 4 19 8 14',ICE,2.3),'tasks list-checkmark-circle')
put('target','目标',line('M13 2A10 10 0 1 0 22 11M12 7A5 5 0 1 0 17 12M12 12 20 4',ICE,2.1)+fill('M16.5 7.5V3.9L20 0V4H24L20.3 7.5Z',ICE),'target')
put('reset','重置',line('M3 9A9.5 9.5 0 1 1 4 17M3 2V9H10',ICE,2.3),'arrow-rotate-counterclockwise')
put('sidebar','侧栏',line('M2 4H22V20H2ZM9 4V20',ICE,2.15)+line('M5.5 7V13',ICE,2.45),'sidebar')
put('sidebarHidden','隐藏侧栏',line('M2 4H22V20H2ZM11 8 7 12 11 16',ICE,2.2),'sidebar-hidden')
put('add','添加',line('M2.5 12H21.5M12 2.5V21.5',ICE,2.45),'plus-lg plus-md plus-sm')
put('merge','合并单元格',line('M2 6V3H22V6M2 18V21H22V18M1 12H9M5 8 9 12 5 16M23 12H15M19 8 15 12 19 16'),'merge')
put('unmerge','拆分单元格',line('M2 6V3H22V6M2 18V21H22V18M9 12H1M5 8 1 12 5 16M15 12H23M19 8 23 12 19 16'),'unmerge')
put('diff','增删对照',line('M1 7H12M6.5 1.5V12.5',LIME,2.4)+line('M11 17.5H23',RED,2.4)+line('M3 21 21 3',STEEL,1.65),'plus-minus-square square-plus-minus')
put('send','发送到联系人',fill('M1 9 23 1 15 23 10 14 18 6 8.4 12.7Z',ICE),'paper-plane')
put('eye','查看',line('M1.6 12Q12 -3.4 22.4 12Q12 27.4 1.6 12Z',ICE,2.2)+disc(12,12,3.7,ICE),'eye')
put('bookmark','书签',line('M5 2.5H19V21L12 16.5 5 21Z',ICE,2.2),'bookmark')
put('saved','已收藏',fill('M4.5 2H19.5V22L12 17.2 4.5 22Z',ICE),'bookmark-fill')
put('paperclip','附件',line('M17 7 8.7 15.3A2.2 2.2 0 1 1 5.6 12.2L14 3.8A4.3 4.3 0 1 1 20.1 9.9L10.7 19.3A6.1 6.1 0 0 1 2.1 10.7L9 3.8',ICE,2.05),'paperclip')
put('stack','工作栈',line('M2 8 12 3 22 8 12 13ZM2 13 12 18 22 13M4.5 18.5 12 22 19.5 18.5'),'stack')
put('tag','标签',line('M2 3H12L22 13 13 22 2 11Z')+disc(7.3,8,2,ICE),'tag')
put('tagFill','当前标签',fill('M1 2H12L23 13 13 23 1 11ZM5 5V9H9V5Z',ICE),'tag-fill')
put('book','阅读',line('M1.5 4Q8 3 12 6Q16 3 22.5 4V18Q16 17 12 20Q8 17 1.5 18ZM12 6V20'),'book-open')
put('gauge','用量',line('M3.4 17A10 10 0 1 1 20.6 17M12 2V6M4 7 7 9M16.9 8 11 15',ICE,2.2)+disc(11.4,14.6,2.45,ICE),'gauge')
put('model','模型',line('M2.7 7 12 2 21.3 7V17L12 22 2.7 17ZM2.7 7 12 12 21.3 7M12 12V22'),'cube')
put('plan','计划',line('M8 17C8 13 5 13 5 9A7 7 0 1 1 19 9C19 13 16 13 16 17ZM8.5 21H15.5M12 17V12L15 9',ICE,2.15),'lightbulb lightbulb-rays')
put('map','地图',line('M1.8 6 9 3 15 6 22.2 3V18L15 21 9 18 1.8 21ZM9 3V18M15 6V21'),'map')


back = fill('M1 12 10 3 12 5 6.2 10.7H22V13.3H6.2L12 19 10 21Z',ICE)
put('left','返回',back,'arrow-left-lg arrow-left-md')
put('forward','前进',flip(back),'arrow-right-lg arrow-right-md')
put('upRight','跳转',fill('M3 19 16.5 5.5H8V3H21V16H18.5V7.5L5 21Z',ICE),'arrow-up-right-lg arrow-up-right-md arrow-up-right-sm')
put('clipboard','剪贴板',line('M8 5H4V21H20V5H16M8 2H16V7H8ZM8 11H16M8 15H13',ICE,2.1),'clipboard')
put('info','详情',line('M14 2.25A9.85 9.85 0 1 0 21.75 10M12 11V18M17.5 3.5 20.5 6.5',ICE,2.35)+disc(12,7,1.6,ICE),'info-circle circle-info')
put('downloadLine','保存',line('M2 21H22M5.5 10 12 16.5 18.5 10M12 1V16',ICE,2.35),'arrow-down-line-horizontal')
put('uploadLine','上传',line('M2 21H22M5.5 9 12 2.5 18.5 9M12 3V17',ICE,2.35),'arrow-up-line-horizontal')
put('settings','设置',ring(12,12,7.55,ICE,2.75)+ring(12,12,2.3,ICE,1.95)+line('M12 1V5M12 19V23M2.5 6.5 6 8.5M18 15.5 21.5 17.5M2.5 17.5 6 15.5M18 8.5 21.5 6.5',ICE,3.4),'gear')
section = '通讯'
put('relay','多路会话',line('M8 10.5A7.6 7.6 0 1 1 14 16.5M16.2 13.6A7.5 7.5 0 1 1 10.2 7.5',ICE,2.15)+fill('M7.5 16 10 9H12.5L10 16ZM12 16 14.5 9H17L14.5 16Z',CYAN),'multicolor-chat-bubble-on-chat-bubble')
put('contact','成员消息',line('M10 19A8.5 8.5 0 1 1 19 8M6 8H14M6 12H10',ICE,2)+disc(17.3,13.5,3,CYAN)+fill('M11.6 22C11.6 16 23 16 23 22Z'),'multicolor-text-bubble-figure')


put('chatHappy','满意',channel+line('M7.5 10.5Q12 17.5 16.5 10.5',LIME,2.35))
put('chatSad','不满意',channel+line('M7.5 14Q12 7 16.5 14',RED,2.35))
section = 'Git'
put('network','节点网络',line('M8 6H16M6.5 8.75 10.5 16M17.5 8.75 13.5 16',ICE,2.1)+ring(5.2,6,2.7)+ring(18.8,6,2.7)+gem(12,18.5,4.4,CYAN))
put('exchange','切换方向',line('M1 7H15M10 2 15 7 10 12',ICE,2.3)+line('M23 17H9M14 12 9 17 14 22',CYAN,2.3),'arrow-left-arrow-right')
section = '工作区'
put('inspectFile','查找文件',line('M10 21H3V3H14L19 8V10M13 3V9H18M18.5 18.5 22.5 22.5')+ring(15.7,15.7,4.3))
put('magicEdit','智能编辑',fill('M4 22 5 17 17.5 4.5 21 8 8.5 20.5ZM18.7 3.3 20.2 1.8 23.7 5.3 22.2 6.8Z',ICE)+gem(6.5,6,4,GOLD),'pencil-sparkle')
put('unlink','解除链接',line('M3 2 22 21M8 10 4 14A4.1 4.1 0 0 0 10 20L13 17M11 7 14 4A4.1 4.1 0 0 1 20 10L17 13',ICE,2.4),'unlink')
put('vertical','更多选项',''.join(gem(12,y,3,ICE) for y in (4.5,12,19.5)),'ellipsis-vertical')



# 执行 python3 tools/generate_icons.py 同步母版、主题和预览页。
# 控件适配与短签名留在 theme.css，换图不需要本机 Codex 的原始资源。
ALIASES = {
    'review': 'prOpen', 'git': 'prOpen', 'goal': 'target', 'unread': 'eye',
    'section': 'summary', 'delete': 'trash', 'invite': 'send', 'plus': 'add',
    'open': 'folderOpen', 'left': 'sidebar', 'right': 'sidebarHidden',
    'back': 'left', 'doc': 'file', 'mark': 'bookmark', 'pinAlt': 'pin',
    'returnArrow': 'left', 'externalLink': 'open',
}


def render(css, html):
    keys = re.findall(r'--ns-signal-id:(\w+);', css)
    if len(keys) != len(ART) or set(keys) != set(ART):
        raise ValueError('请核对主题中的图标选择器和母版名称')
    if not set(ALIASES.values()).issubset(ART):
        raise ValueError('预览映射使用了未定义的图标')
    drawings = {}
    labels = {}
    for key, drawing in ART.items():
        src = f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'>{drawing}</svg>"
        ET.fromstring(src)
        uri = 'url("data:image/svg+xml,' + quote(src, safe="=' .-/,:") + '")'
        mono = set(re.findall('#[0-9a-f]{6}', drawing)) == {ICE}
        paint = ('background:currentColor!important;mask:var(--ns-signal-art) center/contain no-repeat!important;'
                 if mono else 'mask:none!important;background:var(--ns-signal-art) center/contain no-repeat!important;')
        pattern = rf'(--ns-signal-id:{key};\s+--ns-signal-art:)[^\n]+\n[^\n]+'
        css, n = re.subn(pattern, lambda m: m[1]+uri+';\n      '+paint, css)
        if n != 1:
            raise ValueError(f'请先为 {key} 指定唯一一组控件选择器')
        drawings[key] = drawing.replace(ICE, 'currentColor') if mono else drawing
        alias = {'left':'returnArrow', 'open':'externalLink'}.get(key, key)
        labels[alias] = [NAMES[key], SECTIONS[key]]
        if key == 'prChecks':
            # 预览页补画三种示例。应用保留 Codex 的原生检查徽标。
            drawings[key] = drawing + disc(18, 18, 3.7, GOLD)
            drawings['prSuccess'] = drawing + line('M14.5 18 17.2 20.7 22 15.3', LIME, 2.35, 'round')
            drawings['prFailure'] = drawing + line('M15 15 21 21M15 21 21 15', RED, 2.35, 'round')
            labels[key] = ['检查中', 'Git']
            labels['prSuccess'] = ['检查通过', 'Git']
            labels['prFailure'] = ['检查失败', 'Git']

    def data(value):
        return json.dumps(value, indent=1, ensure_ascii=False)
    js = ('// BEGIN signal drawings\nconst signalMarks=' + data(drawings)
          + '\nconst signalAliases=' + data(ALIASES)
          + '\nconst signalLabels=' + data(labels) + '\n// END signal drawings')
    for pattern, replacement in [
        ('// BEGIN signal drawings.*?// END signal drawings', js),
        ('<style id="release-css">.*?</style>', '<style id="release-css">'+css+'</style>'),
    ]:
        html, n = re.subn(pattern, lambda _: replacement, html, flags=re.S)
        if n != 1:
            raise ValueError('预览页缺少唯一的图标或主题样式区块')
    return css, html

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description="更新图标母版和离线预览")
    parser.add_argument('--check', action='store_true', help='仅检查生成结果')
    args = parser.parse_args()
    repo = Path(__file__).resolve().parents[1]
    paths = [repo/'theme.css', repo/'docs/index.html']
    originals = [p.read_text(encoding='utf-8') for p in paths]
    for path, old, new in zip(paths, originals, render(*originals)):
        if old == new:
            continue
        if args.check:
            raise SystemExit(f'{path.name} 未同步')
        path.write_text(new, encoding='utf-8')
    print(f'已核对 {len(ART)} 个图标母版')
