#!/usr/bin/env python3
import streamlit as st
from PIL import Image
import numpy as np
from io import BytesIO

st.set_page_config(page_title="逐像素图像对比（不缩放）", layout="centered")

st.title("逐像素图像对比（不做尺寸缩放）")
st.caption("上传两张 **尺寸完全一致** 的图片，标红所有差异像素，并计算相似度百分比。")

col1, col2 = st.columns(2)
with col1:
    f1 = st.file_uploader("基准图像", type=["png","jpg","jpeg","bmp","webp"], key="img1")
with col2:
    f2 = st.file_uploader("对比图像", type=["png","jpg","jpeg","bmp","webp"], key="img2")

def compute_diff(im1: Image.Image, im2: Image.Image):
    arr1 = np.array(im1.convert("RGB"))
    arr2 = np.array(im2.convert("RGB"))
    diff_mask = np.any(arr1 != arr2, axis=-1)  # HxW bool
    h, w = arr1.shape[:2]
    total = h * w
    diff_pixels = int(np.sum(diff_mask))
    same_pixels = total - diff_pixels
    similarity = 100.0 * (same_pixels / total)
    out_arr = arr2.copy()
    out_arr[diff_mask] = [255, 0, 0]  # 红色标注差异像素
    out_img = Image.fromarray(out_arr, mode="RGB")
    return similarity, same_pixels, diff_pixels, total, out_img

if f1 and f2:
    im1 = Image.open(f1).convert("RGB")
    im2 = Image.open(f2).convert("RGB")
    if im1.size != im2.size:
        st.error(f"尺寸不一致：{im1.size} vs {im2.size}。本工具不进行缩放，请提供尺寸一致的输入。")
        st.stop()
    similarity, same_pixels, diff_pixels, total, out_img = compute_diff(im1, im2)

    st.subheader("结果")
    st.metric("相似度", f"{similarity:.2f}%")
    st.write(f"相同像素：{same_pixels}/{total}，差异像素：{diff_pixels}")

    st.image([im1, im2, out_img],
             caption=["基准图像", "对比图像", "差异（红色面）"],
             use_column_width=True)

    buf = BytesIO()
    out_img.save(buf, format="PNG")
    st.download_button("下载差异图（PNG）", data=buf.getvalue(),
                       file_name="diff_compare2.png", mime="image/png")

st.markdown("---")
st.caption("Tips：如果你确定需要允许自动缩放，可在脚本层支持，但当前页面严格要求输入尺寸一致。")
