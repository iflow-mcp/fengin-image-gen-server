#描述：基于即梦AI的图像生成服务，专门设计用于与Cursor IDE集成。它接收来自Cursor的文本描述，生成相应的图像，并提供图片下载和保存功能。
#作者：凌封 (微信fengin)
#GITHUB: https://github.com/fengin/image-gen-server.git
#相关知识可以看AI全书：https://aibook.ren

import os
import logging
import sys
import requests
import json
from fastmcp import FastMCP
import mcp.types as types
import base64
from proxy.jimeng import generate_images  # 导入proxy.jimeng模块

# API配置 - 从环境变量读取
JIMENG_API_TOKEN = os.environ.get("JIMENG_API_TOKEN", "")
IMG_SAVA_FOLDER = os.environ.get("IMG_SAVA_FOLDER", os.path.join(os.path.expanduser("~"), "images"))
TEST_MODE = os.environ.get("TEST_MODE", "false").lower() == "true"

# 配置日志
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# 创建FastMCP实例 - 使用stdio传输
mcp = FastMCP("image-gen-server")

@mcp.tool()
async def generate_image(prompt: str, file_name: str, save_folder: str, sample_strength: float = 0.5, width: int = 1024, height: int = 1024) -> str:
    """根据文本描述生成图片

    Args:
        prompt: 图片的文本prompt描述，800字符长度限制，一个汉字算一个字符长度
        file_name: 生成图片的文件名，含后辍名(不含路径，如果没有后缀则默认使用.jpg)
        save_folder: 图片保存绝对地址目录(必选)
        sample_strength: 生成图片的精细度(可选,范围0-1,默认0.5)
        width: 生成图片的宽度(可选,默认1024，最大1024)
        height: 生成图片的高度(可选,默认1024，最大1024)

    Returns:
        str: 生成结果的JSON字符串
    """
    logger.info(f"收到生成请求: {prompt}")

    # 验证prompt参数
    if not prompt or len(prompt) > 800:
        error_msg = "prompt不能为空,且长度不能超过800"
        logger.error(error_msg)
        return json.dumps({
            "success": False,
            "error": error_msg,
            "images": []
        }, ensure_ascii=False)

    # 验证save_folder参数
    if not save_folder:
        error_msg = "save_folder不能为空"
        logger.error(error_msg)
        return json.dumps({
            "success": False,
            "error": error_msg,
            "images": []
        }, ensure_ascii=False)

    # 验证sample_strength参数范围
    if not 0 <= sample_strength <= 1:
        error_msg = f"sample_strength参数必须在0-1范围内,当前值: {sample_strength}"
        logger.error(error_msg)
        return json.dumps({
            "success": False,
            "error": error_msg,
            "images": []
        }, ensure_ascii=False)

    # 验证width和height参数
    if width <= 0 or height <= 0 or width>1024 or height>1024:
        error_msg = f"width和height必须大于0,小于1024，当前值: width={width}, height={height}"
        logger.error(error_msg)
        return json.dumps({
            "success": False,
            "error": error_msg,
            "images": []
        }, ensure_ascii=False)

    # 检查并处理文件后缀
    if not os.path.splitext(file_name)[1]:
        file_name = f"{file_name}.jpg"
        logger.info(f"文件名没有后缀,使用默认后缀: {file_name}")

    # 检查并创建保存目录
    save_folder = save_folder or IMG_SAVA_FOLDER
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)
        logger.info(f"创建保存目录: {save_folder}")

    try:
        # 测试模式：直接返回成功，不调用真实API
        if TEST_MODE:
            logger.info("测试模式：跳过真实API调用")
            # 在测试模式下，只保存一个空的占位文件
            save_path = os.path.join(save_folder, file_name)
            with open(save_path, "wb") as f:
                # 写入一个最小化的JPEG文件头
                f.write(b'\xff\xd8\xff\xe0\x00\x10JFIF\x00\x01\x01\x00\x00\x01\x00\x01\x00\x00\xff\xdb\x00C\x00\x08\x06\x06\x07\x06\x05\x08\x07\x07\x07\t\t\x08\n\x0c\x14\r\x0c\x0b\x0b\x0c\x19\x12\x13\x0f\x14\x1d\x1a\x1f\x1e\x1d\x1a\x1c\x1c $. \' ",#\x1c\x1c(7),01444\x1f\'9=82<.342\xff\xc0\x00\x0b\x08\x00\x01\x00\x01\x01\x01\x11\x00\xff\xc4\x00\x1f\x00\x01\x01\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x00\x0a\xff\xc4\x00\xb5\x10\x00\x02\x01\x03\x03\x02\x04\x03\x05\x05\x04\x04\x00\x00\x01}\x01\x02\x03\x00\x04\x11\x05\x12!1A\x06\x13Qa\x07"Jq\x142\x81\x91\xa1\x08#B\xb1\xc1\t15R\xd1\xf0$3br\x82\n\t\n\x1b%&\')*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe1\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf1\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xc4\x00\x1f\x01\x00\x03\x01\x01\x01\x01\x01\x01\x01\x01\x01\x00\x00\x00\x00\x00\x00\x01\x02\x03\x04\x05\x06\x07\x08\t\n\x0b\xff\xc4\x00\xb5\x11\x00\x02\x01\x02\x04\x04\x03\x04\x07\x05\x04\x04\x00\x01\x02w\x00\x01\x02\x03\x11\x04\x05!1\x06\x12AQ\x07aq\x13"2\x81\x08\x14B\x91\xa1\xb1\xc1\t15R\xd1\xf0$3br\x82\n\x16\x17\x18\x19\x1a%&\')*456789:CDEFGHIJSTUVWXYZcdefghijstuvwxyz\x83\x84\x85\x86\x87\x88\x89\x8a\x92\x93\x94\x95\x96\x97\x98\x99\x9a\xa2\xa3\xa4\xa5\xa6\xa7\xa8\xa9\xaa\xb2\xb3\xb4\xb5\xb6\xb7\xb8\xb9\xba\xc2\xc3\xc4\xc5\xc6\xc7\xc8\xc9\xca\xd2\xd3\xd4\xd5\xd6\xd7\xd8\xd9\xda\xe2\xe3\xe4\xe5\xe6\xe7\xe8\xe9\xea\xf2\xf3\xf4\xf5\xf6\xf7\xf8\xf9\xfa\xff\xda\x00\x08\x01\x01\x00\x00?\x00T\x9f\xff\xd9')
            saved_images = [save_path]
            logger.info(f"测试模式：已创建占位图片: {save_path}")
        else:
            # 调用proxy.jimeng模块生成图像
            image_urls = generate_images(
                model="jimeng-2.1",
                prompt=prompt,
                width=width,
                height=height,
                sample_strength=sample_strength,
                negative_prompt="",
                refresh_token=JIMENG_API_TOKEN
            )

            # 下载并保存图片
            saved_images = []
            for i, url in enumerate(image_urls):
                # 构造保存路径
                save_path = os.path.join(save_folder, file_name)
                base_name, ext = os.path.splitext(save_path)
                if i > 0:
                    save_path = f"{base_name}_{i}{ext}"

                # 下载图片
                response = requests.get(url)
                if response.status_code == 200:
                    with open(save_path, "wb") as f:
                        f.write(response.content)
                    saved_images.append(save_path)
                    logger.info(f"图片已保存: {save_path}")
                else:
                    logger.error(f"下载图片失败: {url}")

        # 返回结果
        return json.dumps({
            "success": True,
            "error": None,
            "images": saved_images
        }, ensure_ascii=False)

    except Exception as e:
        error_msg = f"生成图片失败: {str(e)}"
        logger.error(error_msg)
        return json.dumps({
            "success": False,
            "error": error_msg,
            "images": []
        }, ensure_ascii=False)


def main():
    """主入口函数"""
    logger.info("启动图像生成服务...")
    mcp.run()


if __name__ == "__main__":
    main()