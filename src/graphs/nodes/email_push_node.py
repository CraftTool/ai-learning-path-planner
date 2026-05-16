"""
节点9: 邮件推送节点
使用邮件集成发送学习路径PDF到用户邮箱
"""
import json
import smtplib
import ssl
import time
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from email.header import Header
from email.utils import formataddr, formatdate, make_msgid
from typing import Dict, Any, List
from langchain_core.runnables import RunnableConfig
from langgraph.runtime import Runtime
from coze_coding_utils.runtime_ctx.context import Context
from coze_workload_identity import Client as IdentityClient
from cozeloop.decorator import observe
from graphs.state import EmailPushInput, EmailPushOutput


@observe
def email_push_node(
    state: EmailPushInput,
    config: RunnableConfig,
    runtime: Runtime[Context]
) -> EmailPushOutput:
    """
    title: 邮件推送
    desc: 发送学习路径PDF到用户邮箱，包含学习路径摘要和下周预告
    integrations: 邮件
    """
    ctx = runtime.context
    
    # 获取邮件配置
    try:
        identity_client = IdentityClient()
        email_credential = identity_client.get_integration_credential("integration-email-imap-smtp")
        email_config = json.loads(email_credential)
    except Exception as e:
        return EmailPushOutput(
            email_sent=False,
            total_weeks=state.weeks,
            total_hours=0,
            highlights=[]
        )
    
    # 构建邮件内容
    subject = f"📚 {state.skill} - {state.weeks}周学习路径规划"
    
    html_content = f"""
    <html>
    <body style="font-family: Arial, sans-serif; max-width: 600px; margin: 0 auto;">
        <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; text-align: center;">
            <h1 style="color: white; margin: 0;">📚 AI学习路径规划</h1>
            <p style="color: white; margin-top: 10px;">{state.skill} · {state.weeks}周系统学习</p>
        </div>
        
        <div style="padding: 20px; background: #f9f9f9;">
            <h2 style="color: #333;">🎉 您的学习路径已生成！</h2>
            <p>我们已为您量身定制了<strong>{state.weeks}周</strong>的{state.skill}学习路径。</p>
            
            <div style="background: white; padding: 15px; border-radius: 8px; margin: 20px 0;">
                <h3 style="color: #667eea; margin-top: 0;">📊 学习概览</h3>
                <ul style="color: #666;">
                    <li>系统化学习路径，循序渐进</li>
                    <li>每周配套学习资源与练习题</li>
                    <li>里程碑检验点，确保学习效果</li>
                    <li>实战项目巩固学习成果</li>
                </ul>
            </div>
            
            <div style="text-align: center; margin: 30px 0;">
                <a href="{state.pdf_url}" style="background: #667eea; color: white; padding: 15px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                    📥 下载完整学习路径PDF
                </a>
            </div>
            
            <p style="color: #999; font-size: 12px;">
                如无法点击链接，请复制以下地址到浏览器：<br>
                <a href="{state.pdf_url}" style="color: #667eea; word-break: break-all;">{state.pdf_url}</a>
            </p>
        </div>
        
        <div style="background: #333; color: #999; padding: 20px; text-align: center; font-size: 12px;">
            <p>此邮件由 AI学习路径规划师 自动发送</p>
            <p>祝您学习愉快！ 🎓</p>
        </div>
    </body>
    </html>
    """
    
    # 发送邮件
    try:
        msg = MIMEMultipart("alternative")
        msg["From"] = formataddr(("AI学习路径规划师", email_config["account"]))
        msg["To"] = state.email
        msg["Subject"] = Header(subject, "utf-8")
        msg["Date"] = formatdate(localtime=True)
        msg["Message-ID"] = make_msgid()
        
        # 添加HTML内容
        html_part = MIMEText(html_content, "html", "utf-8")
        msg.attach(html_part)
        
        # 发送
        ctx_ssl = ssl.create_default_context()
        ctx_ssl.minimum_version = ssl.TLSVersion.TLSv1_2
        
        with smtplib.SMTP_SSL(
            email_config["smtp_server"],
            email_config["smtp_port"],
            context=ctx_ssl,
            timeout=30
        ) as server:
            server.ehlo()
            server.login(email_config["account"], email_config["auth_code"])
            server.sendmail(email_config["account"], [state.email], msg.as_string())
            server.quit()
        
        # 构建亮点摘要
        highlights: List[str] = [
            f"{state.weeks}周系统学习",
            "配套学习资源与练习题",
            "里程碑检验点",
            "实战项目巩固"
        ]
        
        return EmailPushOutput(
            email_sent=True,
            total_weeks=state.weeks,
            total_hours=state.weeks * 10,  # 估算每周10小时
            highlights=highlights
        )
        
    except Exception as e:
        return EmailPushOutput(
            email_sent=False,
            total_weeks=state.weeks,
            total_hours=0,
            highlights=[]
        )
