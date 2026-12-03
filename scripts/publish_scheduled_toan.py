# -*- coding: utf-8 -*-
"""
Auto-Publisher for Toán Online Tests (vatli102.com)
Checks toan/schedule_manifest.json and automatically publishes scheduled tests
when their scheduled_date arrives (GMT+7 / Asia/Ho_Chi_Minh).
"""

import os
import sys
import json
import shutil
import re
import datetime

if sys.stdout.encoding != 'utf-8':
    try:
        sys.stdout.reconfigure(encoding='utf-8')
    except Exception:
        pass

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TOAN_DIR = os.path.join(BASE_DIR, "toan")
MANIFEST_PATH = os.path.join(TOAN_DIR, "schedule_manifest.json")
DRAFTS_DIR = os.path.join(TOAN_DIR, "scheduled_drafts")
TOAN_INDEX = os.path.join(TOAN_DIR, "index.html")
ROOT_INDEX = os.path.join(BASE_DIR, "index.html")
SITEMAP_XML = os.path.join(BASE_DIR, "sitemap.xml")


def replace_block(html, start_marker, end_marker, new_inner):
    pattern = re.compile(
        re.escape(start_marker) + r".*?" + re.escape(end_marker),
        re.DOTALL,
    )
    if not pattern.search(html):
        return html
    return pattern.sub(f"{start_marker}\n{new_inner}\n{end_marker}", html, count=1)


def publish_item_links(item, today_str):
    grade = item["grade"]
    slug = item["slug"]
    docx_name = item.get("docx_name", "")
    de_num = item.get("de_num", 2)
    mkey = item.get("marker_key", f"DE{de_num}")
    title = item["title"]
    summary = item.get("summary", "Bám sát Ma trận &amp; Bản đặc tả cuối HK1 Sở GD&amp;ĐT • Bộ câu hỏi mới 100%")

    url_path = f"/toan/{grade}/{slug}/"
    docx_path = f"{url_path}{docx_name}"

    # 1. Update toan/lop-12/index.html
    lop_index = os.path.join(TOAN_DIR, grade, "index.html")
    if os.path.exists(lop_index):
        with open(lop_index, "r", encoding="utf-8") as f:
            html = f.read()
        published_card = f'''                <!-- Đề Kiểm Tra Cuối Kì 1 - Đề Số {de_num} (ĐÃ PHÁT HÀNH) -->
                <div class="bg-white rounded-2xl border-2 border-emerald-500 p-6 shadow-sm hover:shadow-xl transition-all duration-300 flex flex-col justify-between space-y-5 group relative overflow-hidden">
                    <div class="absolute -top-3 right-6 bg-gradient-to-r from-emerald-600 to-teal-600 text-white text-[11px] font-extrabold px-3 py-1 rounded-full shadow-md mt-5">
                        MỚI PHÁT HÀNH
                    </div>
                    <div class="space-y-4 relative z-10">
                        <div class="flex items-center justify-between">
                            <span class="text-xs font-extrabold px-3 py-1 rounded-lg bg-emerald-100 text-emerald-800 flex items-center gap-1.5">
                                <i class="fa-solid fa-fire text-amber-500"></i> ĐỀ SỐ 0{de_num} • CUỐI KÌ 1
                            </span>
                            <span class="text-xs font-bold text-slate-500 flex items-center gap-1.5">
                                <i class="fa-regular fa-clock text-amber-500"></i> 90 phút
                            </span>
                        </div>
                        <div>
                            <h3 class="font-extrabold text-slate-900 text-lg group-hover:text-emerald-600 transition-colors leading-snug">
                                {title}
                            </h3>
                            <p class="text-xs text-slate-500 mt-2 leading-relaxed">
                                {summary}
                            </p>
                        </div>
                        <div class="bg-slate-50 rounded-xl p-3 space-y-1.5 text-xs text-slate-600 border border-slate-100">
                            <div class="flex items-center justify-between">
                                <span><i class="fa-solid fa-circle-question text-indigo-500"></i> Phần I: Nhiều lựa chọn</span>
                                <span class="font-bold text-slate-800">12 câu (3,0đ)</span>
                            </div>
                            <div class="flex items-center justify-between">
                                <span><i class="fa-solid fa-circle-check text-emerald-500"></i> Phần II: Đúng / Sai</span>
                                <span class="font-bold text-slate-800">4 câu - 16 ý (4,0đ)</span>
                            </div>
                            <div class="flex items-center justify-between">
                                <span><i class="fa-solid fa-pen-to-square text-amber-500"></i> Phần III: Trả lời ngắn</span>
                                <span class="font-bold text-slate-800">6 câu (3,0đ)</span>
                            </div>
                        </div>
                    </div>
                    <div class="space-y-2 pt-2 border-t border-slate-100 relative z-10">
                        <a href="{url_path}" class="w-full py-3 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white font-extrabold text-sm rounded-xl shadow-md transition-all flex items-center justify-center gap-2">
                            <i class="fa-solid fa-play"></i> Làm Đề Trực Tuyến &amp; Chấm Điểm
                        </a>
                        <a href="{docx_path}" download class="w-full py-2 bg-slate-100 hover:bg-emerald-50 text-slate-700 hover:text-emerald-700 font-bold text-xs rounded-xl transition-all flex items-center justify-center gap-2 border border-slate-200">
                            <i class="fa-solid fa-file-word text-blue-600"></i> Tải đề Word (.docx) bản in chuẩn
                        </a>
                    </div>
                </div>'''
        html = replace_block(html, f"<!-- SCHEDULED_TOAN12_{mkey}_START -->", f"<!-- SCHEDULED_TOAN12_{mkey}_END -->", published_card)
        with open(lop_index, "w", encoding="utf-8") as f:
            f.write(html)

    # 2. Update toan/index.html
    if os.path.exists(TOAN_INDEX):
        with open(TOAN_INDEX, "r", encoding="utf-8") as f:
            t_html = f.read()
        nav_link = f'''                                    <a href="{url_path}" class="block pl-4 pr-2 py-1 rounded text-[11px] font-semibold text-emerald-700 hover:text-emerald-900 hover:bg-emerald-50 transition-colors flex items-center gap-1.5">
                                        <i class="fa-solid fa-angle-right text-[10px]"></i> Đề kiểm tra cuối kì 1 (Đề {de_num})
                                    </a>'''
        t_html = replace_block(t_html, f"<!-- SCHEDULED_TOAN_{mkey}_NAV_START -->", f"<!-- SCHEDULED_TOAN_{mkey}_NAV_END -->", nav_link)

        card_link = f'''                <!-- Đề kiểm tra > Lớp 12 > Đề kiểm tra cuối kì 1 (Đề số {de_num}) -->
                <div class="bg-white rounded-3xl border-2 border-emerald-500 p-6 shadow-sm hover:shadow-xl transition-all flex flex-col justify-between space-y-4">
                    <div class="space-y-3">
                        <div class="flex items-center justify-between flex-wrap gap-2">
                            <span class="text-xs font-extrabold px-3 py-1 rounded-full bg-emerald-100 text-emerald-800 border border-emerald-200 flex items-center gap-1.5">
                                <i class="fa-solid fa-graduation-cap text-emerald-600"></i> LỚP 12 • ĐỀ CUỐI KÌ 1 (ĐỀ {de_num})
                            </span>
                            <span class="text-[11px] font-extrabold px-2.5 py-0.5 rounded-full bg-emerald-100 text-emerald-700 border border-emerald-200">MỚI PHÁT HÀNH</span>
                        </div>
                        <h3 class="font-extrabold text-slate-900 text-lg">
                            <a href="{url_path}" class="hover:text-emerald-600 transition-colors">
                                {title}
                            </a>
                        </h3>
                        <p class="text-slate-500 text-xs font-medium">{summary}</p>
                        <div class="flex flex-wrap items-center gap-2 text-[11px] text-slate-600 font-semibold pt-1">
                            <span class="px-2.5 py-1 bg-slate-100 rounded-lg"><i class="fa-solid fa-clock text-blue-600"></i> 90 Phút</span>
                            <span class="px-2.5 py-1 bg-slate-100 rounded-lg"><i class="fa-solid fa-list-check text-indigo-600"></i> 3 Phần • 34 lệnh hỏi</span>
                            <span class="px-2.5 py-1 bg-slate-100 rounded-lg"><i class="fa-solid fa-file-excel text-emerald-600"></i> Chấm tự động + Word</span>
                        </div>
                    </div>
                    <div class="pt-3 border-t border-slate-100 flex flex-col sm:flex-row items-center gap-2.5">
                        <a href="{url_path}" class="w-full sm:flex-1 py-2.5 px-4 rounded-xl bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white font-extrabold text-xs shadow-md transition-all text-center flex items-center justify-center gap-1.5">
                            <i class="fa-solid fa-play"></i> <span>Làm Đề Số {de_num} Online</span>
                        </a>
                        <a href="{docx_path}" download class="w-full sm:w-auto py-2.5 px-3 rounded-xl border border-blue-200 bg-blue-50 hover:bg-blue-100 text-blue-700 font-bold text-xs transition-colors flex items-center justify-center gap-1.5">
                            <i class="fa-solid fa-file-word"></i> <span>Tải Word (.docx)</span>
                        </a>
                    </div>
                </div>'''
        t_html = replace_block(t_html, f"<!-- SCHEDULED_TOAN_{mkey}_CARD_START -->", f"<!-- SCHEDULED_TOAN_{mkey}_CARD_END -->", card_link)

        list_link = f'''                            <li class="flex items-start gap-2 pt-1 font-bold text-emerald-700">
        <i class="fa-solid fa-file-circle-check text-emerald-600 mt-1 text-[11px] shrink-0"></i>
        <a href="{url_path}" class="hover:underline hover:text-emerald-800">📝 Đề kiểm tra cuối kì 1 (Đề số {de_num}) — Toán 12 (KNTT)</a>
    </li>'''
        t_html = replace_block(t_html, f"<!-- SCHEDULED_TOAN_{mkey}_LIST_START -->", f"<!-- SCHEDULED_TOAN_{mkey}_LIST_END -->", list_link)
        with open(TOAN_INDEX, "w", encoding="utf-8") as f:
            f.write(t_html)

    # 3. Update root index.html dropdown
    if os.path.exists(ROOT_INDEX):
        with open(ROOT_INDEX, "r", encoding="utf-8") as f:
            r_html = f.read()
        nav_link_root = f'''                                    <a href="{url_path}" class="block pl-4 pr-2 py-1 rounded text-[11px] font-semibold text-emerald-700 hover:text-emerald-900 hover:bg-emerald-50 transition-colors flex items-center gap-1.5">
                                        <i class="fa-solid fa-angle-right text-[10px]"></i> Đề kiểm tra cuối kì 1 (Đề {de_num})
                                    </a>'''
        r_html = replace_block(r_html, f"<!-- SCHEDULED_TOAN_{mkey}_NAV_START -->", f"<!-- SCHEDULED_TOAN_{mkey}_NAV_END -->", nav_link_root)
        with open(ROOT_INDEX, "w", encoding="utf-8") as f:
            f.write(r_html)

    # 4. Update sitemap.xml
    if os.path.exists(SITEMAP_XML):
        with open(SITEMAP_XML, "r", encoding="utf-8") as sf:
            s_xml = sf.read()
        full_url = f"https://vatli102.com{url_path}"
        if full_url not in s_xml and "</urlset>" in s_xml:
            new_tag = f'''  <url>
    <loc>{full_url}</loc>
    <lastmod>{today_str}</lastmod>
    <changefreq>weekly</changefreq>
    <priority>0.9</priority>
  </url>
</urlset>'''
            s_xml = s_xml.replace("</urlset>", new_tag)
            with open(SITEMAP_XML, "w", encoding="utf-8") as sf:
                sf.write(s_xml)


def main():
    override_date = os.environ.get("FORCE_TEST_DATE", "").strip()
    if override_date:
        today_str = override_date
    else:
        now_utc = datetime.datetime.now(datetime.timezone.utc)
        now_vn = now_utc + datetime.timedelta(hours=7)
        today_str = now_vn.strftime("%Y-%m-%d")

    print(f"=== KIEM TRA LICH PHAT HANH TOAN (GMT+7: {today_str}) ===")

    if not os.path.exists(MANIFEST_PATH):
        print("Khong tim thay toan/schedule_manifest.json")
        return

    with open(MANIFEST_PATH, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    items = manifest.get("items", [])
    changes_made = False
    published_count = 0

    for item in items:
        s_date = item.get("scheduled_date")
        status = item.get("status")
        item_id = item.get("id")
        grade = item.get("grade")
        slug = item.get("slug")
        title = item.get("title")

        if s_date <= today_str and status == "scheduled":
            print(f"-> Kich hoat phat hanh: {title} (Ngay hen: {s_date})")
            draft_dir = os.path.join(DRAFTS_DIR, item_id)
            target_dir = os.path.join(TOAN_DIR, grade, slug)
            if os.path.exists(draft_dir):
                os.makedirs(target_dir, exist_ok=True)
                for fname in os.listdir(draft_dir):
                    sf = os.path.join(draft_dir, fname)
                    df = os.path.join(target_dir, fname)
                    if os.path.isfile(sf):
                        shutil.copy2(sf, df)
                print(f"   Da sao chep tu scheduled_drafts/{item_id} sang toan/{grade}/{slug}/")

            publish_item_links(item, today_str)
            item["status"] = "published"
            changes_made = True
            published_count += 1

    if changes_made:
        manifest["last_updated"] = today_str
        with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
            json.dump(manifest, f, ensure_ascii=False, indent=2)
        print(f"Hoan tat: Da phat hanh {published_count} de kiem tra Toan!")
    else:
        print("Chua toi ngay hen phat hanh hoac tat ca de da duoc phat hanh.")


if __name__ == "__main__":
    main()
