#!/usr/bin/env python3
"""Generate UPSC Prelims PDFs, PPTs, and narrated videos in one folder."""

from __future__ import annotations

import json
import subprocess
import textwrap
from dataclasses import dataclass
from pathlib import Path

from fpdf import FPDF
from gtts import gTTS
from PIL import Image, ImageDraw, ImageFont
from pptx import Presentation
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent
PDF_DIR = ROOT / "pdfs"
PPT_DIR = ROOT / "ppts"
VIDEO_DIR = ROOT / "videos"
WORK_DIR = ROOT / ".build"


@dataclass
class Module:
    slug: str
    title: str
    subtitle: str
    slides: list[dict[str, list[str]]]


MODULES: list[Module] = [
    Module(
        slug="01-prelims-overview",
        title="UPSC Prelims Overview",
        subtitle="What Prelims is and how to think about your first attempt",
        slides=[
            {
                "title": "What You Are Preparing For",
                "bullets": [
                    "UPSC Civil Services Prelims has two papers on the same day.",
                    "GS Paper 1 is scored and decides your selection for Mains.",
                    "CSAT Paper 2 is qualifying only; you need about 33 percent.",
                    "Prelims tests breadth, current affairs, and MCQ accuracy under time pressure.",
                ],
            },
            {
                "title": "Can You Start Late?",
                "bullets": [
                    "Yes, if you focus only on Prelims first.",
                    "Six months is enough to build a strong first attempt foundation.",
                    "Two full time jobs make it harder, but audio plus active MCQ blocks can work.",
                    "Do not expect deep Mains preparation in this phase.",
                ],
            },
            {
                "title": "What Prelims Actually Tests",
                "bullets": [
                    "NCERT level concepts across Polity, History, Geography, and Economy.",
                    "Current affairs from the last twelve to eighteen months.",
                    "Environment, science, art and culture, and government schemes.",
                    "Logical elimination, not memorizing every tiny fact.",
                ],
            },
            {
                "title": "Success Formula",
                "bullets": [
                    "One source per subject, revised multiple times.",
                    "Daily current affairs with weekly consolidation.",
                    "Regular MCQ practice with error notebook review.",
                    "Mock tests in the last three months with score tracking.",
                ],
            },
        ],
    ),
    Module(
        slug="02-six-month-plan",
        title="Six Month Prelims Plan",
        subtitle="Month by month roadmap for Prelims only",
        slides=[
            {
                "title": "Month 1: Foundation",
                "bullets": [
                    "Understand the full Prelims syllabus and choose your optional later.",
                    "Start NCERT plus newspaper daily.",
                    "Begin Polity, Modern History, and Geography basics.",
                    "Solve twenty to thirty MCQs daily.",
                ],
            },
            {
                "title": "Month 2 to 3: First Syllabus Pass",
                "bullets": [
                    "Complete Polity, History, Geography, Economy, and Environment once.",
                    "Increase to fifty MCQs daily.",
                    "Start one mini mock every week.",
                    "Maintain a current affairs notebook.",
                ],
            },
            {
                "title": "Month 4: Current Affairs Heavy",
                "bullets": [
                    "Revise months one to three notes.",
                    "Add PIB, schemes, reports, summits, and appointments.",
                    "Run one full GS mock every week.",
                    "Stop collecting new books.",
                ],
            },
            {
                "title": "Month 5: Mock Marathon",
                "bullets": [
                    "Two full Prelims mocks per week.",
                    "Analyze every wrong answer by subject and mistake type.",
                    "Target seventy percent plus accuracy on attempted questions.",
                    "Practice CSAT once every ten days.",
                ],
            },
            {
                "title": "Month 6: Final Sprint",
                "bullets": [
                    "No new topics in the last thirty days.",
                    "Daily one mock or two half mocks plus revision.",
                    "Focus on maps, facts, schemes, and weak areas.",
                    "Sleep well in the last week; protect exam temperament.",
                ],
            },
        ],
    ),
    Module(
        slug="03-working-professional-strategy",
        title="Working Professional Strategy",
        subtitle="Two remote jobs plus podcast style learning",
        slides=[
            {
                "title": "Your Best Model",
                "bullets": [
                    "Use sixty to seventy percent passive audio while working.",
                    "Use thirty to forty percent active study in short focused blocks.",
                    "Prelims is the most audio friendly stage of UPSC.",
                    "Audio alone creates the illusion of preparation; MCQs prevent that.",
                ],
            },
            {
                "title": "What To Listen To While Working",
                "bullets": [
                    "Daily current affairs and newspaper analysis.",
                    "Modern History and Art and Culture in story format.",
                    "Geography facts, national parks, rivers, and climate zones.",
                    "Revision of topics you already studied once actively.",
                ],
            },
            {
                "title": "What Needs Focused Time",
                "bullets": [
                    "Polity articles and constitutional logic the first time.",
                    "Economy numbers, schemes, and budget details.",
                    "Maps, CSAT aptitude, and science concepts.",
                    "All MCQ solving and mock test analysis.",
                ],
            },
            {
                "title": "Daily Time Budget",
                "bullets": [
                    "Four to six hours passive audio during work.",
                    "Ninety to one hundred twenty minutes active study daily.",
                    "Forty minutes for fifty to seventy MCQs plus review.",
                    "Twenty to thirty minutes for maps or fact consolidation.",
                ],
            },
            {
                "title": "Golden Rule",
                "bullets": [
                    "No new audio topic until yesterday's fifty MCQs are done.",
                    "Track mock score, accuracy, and attempt count weekly.",
                    "If mock score stalls for three weeks, cut listening and add MCQs.",
                    "Consistency beats random twelve hour cram days.",
                ],
            },
        ],
    ),
    Module(
        slug="04-daily-weekly-schedule",
        title="Daily and Weekly Schedule",
        subtitle="Practical timetable for busy aspirants",
        slides=[
            {
                "title": "Morning Block",
                "bullets": [
                    "Newspaper plus current affairs notes for forty five to sixty minutes.",
                    "One subject revision or new topic for sixty minutes.",
                    "If possible, do this before work when focus is highest.",
                ],
            },
            {
                "title": "Work Hours Audio Rotation",
                "bullets": [
                    "Monday and Thursday: Polity and governance.",
                    "Tuesday and Friday: History and culture.",
                    "Wednesday and Saturday: Geography and environment.",
                    "Sunday: full revision audio and weekly recap.",
                ],
            },
            {
                "title": "Evening Active Block",
                "bullets": [
                    "Fifty to seventy Prelims MCQs with a timer.",
                    "Review every wrong answer in an error notebook.",
                    "Write ten bullet points from the day's current affairs.",
                    "Spend twenty minutes on India map or fact drilling.",
                ],
            },
            {
                "title": "Weekly Must Do",
                "bullets": [
                    "One full GS mock of one hundred questions.",
                    "One CSAT paper every ten days.",
                    "Revise the full week's current affairs once.",
                    "Check weak subjects and adjust the next week's plan.",
                ],
            },
        ],
    ),
    Module(
        slug="05-booklist-and-resources",
        title="Book List and Resources",
        subtitle="Minimum material list for Prelims only",
        slides=[
            {
                "title": "Core Books",
                "bullets": [
                    "NCERT classes six to twelve for History, Geography, Polity, Economy, and Science.",
                    "Polity: M. Laxmikanth.",
                    "Modern History: A Brief History of Modern India by Spectrum.",
                    "Geography: GC Leong plus NCERT maps.",
                ],
            },
            {
                "title": "Supporting Books",
                "bullets": [
                    "Environment: Shankar IAS, selective chapters only.",
                    "Art and Culture: Nitin Singhania, selective reading.",
                    "Economy: NCERT plus basic notes, avoid book hoarding.",
                    "Current affairs: one monthly compilation plus daily newspaper.",
                ],
            },
            {
                "title": "Practice Material",
                "bullets": [
                    "One test series for Prelims mocks.",
                    "Previous year Prelims papers for trend analysis.",
                    "CSAT previous papers if aptitude is weak.",
                    "Your own error notebook is more valuable than new books.",
                ],
            },
            {
                "title": "What Not To Do",
                "bullets": [
                    "Do not buy ten sources for one subject.",
                    "Do not collect PDFs without solving MCQs.",
                    "Do not start Mains answer writing during Prelims only phase.",
                    "Do not read the entire newspaper; read exam relevant news.",
                ],
            },
        ],
    ),
    Module(
        slug="06-csat-strategy",
        title="CSAT Qualifying Strategy",
        subtitle="Pass Paper 2 safely without wasting time",
        slides=[
            {
                "title": "What CSAT Is",
                "bullets": [
                    "Paper 2 is qualifying, not rank deciding.",
                    "You need roughly thirty three percent to stay eligible.",
                    "Spending too much time here hurts GS preparation.",
                    "Failing CSAT is a real risk if you completely ignore it.",
                ],
            },
            {
                "title": "Who Needs More Practice",
                "bullets": [
                    "Weak at class ten level maths.",
                    "Slow in reading comprehension.",
                    "Uncomfortable with logical reasoning and data interpretation.",
                    "Non engineering backgrounds should still check baseline with one paper.",
                ],
            },
            {
                "title": "Practice Plan",
                "bullets": [
                    "Strong candidates: one CSAT paper every two weeks.",
                    "Weak candidates: thirty minutes daily on comprehension and basic aptitude.",
                    "Use previous year CSAT papers first.",
                    "Focus on accuracy and finishing the paper once.",
                ],
            },
            {
                "title": "Time Allocation Rule",
                "bullets": [
                    "GS Paper 1 gets the majority of your energy.",
                    "CSAT gets maintenance level attention unless mocks show weakness.",
                    "Do not join a heavy CSAT coaching module during Prelims crunch.",
                    "One safe pass is enough; do not chase a high CSAT score.",
                ],
            },
        ],
    ),
    Module(
        slug="07-subject-priority",
        title="Subject Priority for Prelims",
        subtitle="What to study first when time is limited",
        slides=[
            {
                "title": "Highest Priority",
                "bullets": [
                    "Current affairs from the last twelve to eighteen months.",
                    "Polity and governance.",
                    "Modern History.",
                    "Geography including maps.",
                ],
            },
            {
                "title": "Second Priority",
                "bullets": [
                    "Environment and ecology.",
                    "Economy, especially schemes, budget, and RBI related news.",
                    "Art and culture, selective but regular.",
                    "Government reports, bills, committees, and appointments.",
                ],
            },
            {
                "title": "Selective Priority",
                "bullets": [
                    "Science and technology: exam relevant discoveries and missions only.",
                    "Ancient and medieval history: basic NCERT level coverage.",
                    "International relations: major treaties, groups, and conflicts in news.",
                    "Skip low yield rabbit holes until core areas are stable.",
                ],
            },
            {
                "title": "Revision Order For Busy Days",
                "bullets": [
                    "Day 1: Current affairs plus Polity.",
                    "Day 2: History plus Geography.",
                    "Day 3: Economy plus Environment.",
                    "Repeat cycle and add mocks on weekends.",
                ],
            },
        ],
    ),
    Module(
        slug="08-mcq-and-mock-system",
        title="MCQ and Mock Test System",
        subtitle="How to convert knowledge into Prelims marks",
        slides=[
            {
                "title": "Daily MCQ Routine",
                "bullets": [
                    "Minimum thirty to fifty MCQs on normal days.",
                    "Seventy five to one hundred during mock heavy months.",
                    "Use a timer to simulate exam pressure.",
                    "Review wrong answers the same day.",
                ],
            },
            {
                "title": "Error Notebook",
                "bullets": [
                    "Write the question concept, not just the answer.",
                    "Tag each mistake as fact gap, silly error, or guess gone wrong.",
                    "Revise the notebook every Sunday.",
                    "Repeated mistakes reveal your real weak zones.",
                ],
            },
            {
                "title": "Score Targets",
                "bullets": [
                    "Aim for seventy five to eighty five attempted questions in mocks.",
                    "Target seventy percent plus accuracy on attempted questions.",
                    "Safe mock zone in final months: ninety five to one hundred fifteen plus in GS.",
                    "Better to attempt less with higher accuracy than over attempt blindly.",
                ],
            },
            {
                "title": "Mock Analysis Checklist",
                "bullets": [
                    "Which subjects caused the most wrong answers?",
                    "Were mistakes due to lack of revision or new information?",
                    "Did time management force guesses in the last section?",
                    "Turn every mock into a revision list for the next seven days.",
                ],
            },
        ],
    ),
    Module(
        slug="09-current-affairs-workflow",
        title="Current Affairs Workflow",
        subtitle="Daily, weekly, and monthly CA system for Prelims",
        slides=[
            {
                "title": "Daily Workflow",
                "bullets": [
                    "Read one good newspaper or listen to its analysis audio.",
                    "Note schemes, appointments, reports, locations, and policy keywords.",
                    "Convert the top five stories into possible MCQ angles.",
                    "Keep notes short; do not copy full articles.",
                ],
            },
            {
                "title": "Weekly Workflow",
                "bullets": [
                    "Revise all daily CA notes once without opening new sources.",
                    "Link news to static subjects such as Polity, Economy, and Environment.",
                    "Take one CA heavy MCQ set or quiz.",
                    "Discard low yield news like celebrity or repetitive political noise.",
                ],
            },
            {
                "title": "Monthly Workflow",
                "bullets": [
                    "Use one monthly compilation for gap filling only.",
                    "Prepare a one page summary of major schemes and reports.",
                    "Check if any topic appeared repeatedly in mocks or quizzes.",
                    "Update your revision folder, not your bookmark folder.",
                ],
            },
            {
                "title": "High Yield CA Themes",
                "bullets": [
                    "Government schemes and ministry linked initiatives.",
                    "Environment conferences, species, parks, and climate updates.",
                    "Science missions, space, biotech, and cyber news.",
                    "International groups, treaties, and India related developments.",
                ],
            },
        ],
    ),
    Module(
        slug="10-daily-audio-email-setup",
        title="Daily Audio Email Setup",
        subtitle="Automated Prelims current affairs audio every morning",
        slides=[
            {
                "title": "What The Automation Does",
                "bullets": [
                    "Fetches headlines from The Hindu and Indian Express RSS feeds.",
                    "Builds a Prelims focused listenable script.",
                    "Converts the script into MP3 audio.",
                    "Emails the audio and text every morning through SMTP.",
                ],
            },
            {
                "title": "What You Need",
                "bullets": [
                    "Your recipient email address.",
                    "A sender Gmail account with an App Password.",
                    "A small server or computer that can run a daily cron job.",
                    "Optional OpenAI API key for better analysis quality.",
                ],
            },
            {
                "title": "Setup Steps",
                "bullets": [
                    "Copy upsc-daily-audio/.env.example to .env and fill credentials.",
                    "Install Python dependencies from requirements.txt.",
                    "Run python -m src.main once for a test email.",
                    "Enable deploy/install.sh or cron for daily six thirty AM delivery.",
                ],
            },
            {
                "title": "How To Use The Audio",
                "bullets": [
                    "Listen during work for current affairs coverage.",
                    "Extract five facts and turn them into MCQs.",
                    "Do not treat the email as a substitute for mock tests.",
                    "Keep a twenty minute daily active MCQ block no matter what.",
                ],
            },
        ],
    ),
]


def ensure_dirs() -> None:
    for path in (PDF_DIR, PPT_DIR, VIDEO_DIR, WORK_DIR):
        path.mkdir(parents=True, exist_ok=True)


def wrap_lines(text: str, width: int = 90) -> list[str]:
    return textwrap.wrap(text, width=width) or [text]


def build_pdf(module: Module) -> Path:
    pdf = FPDF(format="A4")
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 18)
    pdf.cell(0, 12, module.title, ln=1)
    pdf.set_font("Helvetica", "", 12)
    pdf.multi_cell(0, 8, module.subtitle)
    pdf.ln(4)

    for idx, slide in enumerate(module.slides, start=1):
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 15)
        pdf.multi_cell(0, 9, f"{idx}. {slide['title']}")
        pdf.ln(2)
        pdf.set_font("Helvetica", "", 12)
        for bullet in slide["bullets"]:
            for line in wrap_lines(bullet, width=95):
                pdf.multi_cell(0, 7, f"- {line}" if line == wrap_lines(bullet, 95)[0] else f"  {line}")
            pdf.ln(1)

    output = PDF_DIR / f"{module.slug}.pdf"
    pdf.output(str(output))
    return output


def build_ppt(module: Module) -> Path:
    prs = Presentation()
    title_slide = prs.slides.add_slide(prs.slide_layouts[0])
    title_slide.shapes.title.text = module.title
    title_slide.placeholders[1].text = module.subtitle

    for slide in module.slides:
        layout = prs.slides.add_slide(prs.slide_layouts[1])
        layout.shapes.title.text = slide["title"]
        body = layout.placeholders[1].text_frame
        body.clear()
        for i, bullet in enumerate(slide["bullets"]):
            p = body.paragraphs[0] if i == 0 else body.add_paragraph()
            p.text = bullet
            p.level = 0
            p.font.size = Pt(20)

    output = PPT_DIR / f"{module.slug}.pptx"
    prs.save(str(output))
    return output


def load_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in candidates:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def render_slide_image(title: str, bullets: list[str], output_path: Path) -> None:
    width, height = 1280, 720
    img = Image.new("RGB", (width, height), color=(18, 32, 64))
    draw = ImageDraw.Draw(img)
    title_font = load_font(42)
    body_font = load_font(28)

    draw.text((70, 50), title, fill=(255, 255, 255), font=title_font)
    draw.line((70, 120, width - 70, 120), fill=(255, 186, 73), width=3)

    y = 150
    for bullet in bullets:
        wrapped = wrap_lines(bullet, width=48)
        draw.text((90, y), "-", fill=(255, 186, 73), font=body_font)
        for i, line in enumerate(wrapped):
            draw.text((120, y), line, fill=(230, 230, 230), font=body_font)
            y += 38
        y += 10
        if y > height - 60:
            break

    img.save(output_path)


def narration_for_module(module: Module) -> str:
    parts = [
        f"{module.title}. {module.subtitle}.",
    ]
    for slide in module.slides:
        parts.append(slide["title"] + ".")
        parts.extend(slide["bullets"])
    return " ".join(parts)


def build_video(module: Module) -> Path:
    module_dir = WORK_DIR / module.slug
    module_dir.mkdir(parents=True, exist_ok=True)
    clip_paths: list[Path] = []

    intro = module_dir / "intro.png"
    render_slide_image(module.title, [module.subtitle], intro)
    slide_images = [intro]

    for idx, slide in enumerate(module.slides, start=1):
        image_path = module_dir / f"slide_{idx:02d}.png"
        render_slide_image(slide["title"], slide["bullets"], image_path)
        slide_images.append(image_path)

    narration = narration_for_module(module)
    audio_path = module_dir / "full_narration.mp3"
    gTTS(text=narration[:4900], lang="en").save(str(audio_path))

    per_slide_seconds = max(4, min(10, int(max(30, len(narration.split())) / max(len(slide_images), 1) / 2.5)))

    for idx, image_path in enumerate(slide_images):
        clip_audio = module_dir / f"clip_{idx:02d}.mp3"
        clip_video = module_dir / f"clip_{idx:02d}.mp4"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-f",
                "lavfi",
                "-i",
                "anullsrc=r=44100:cl=stereo",
                "-t",
                str(per_slide_seconds),
                str(clip_audio),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-loop",
                "1",
                "-i",
                str(image_path),
                "-i",
                str(clip_audio),
                "-c:v",
                "libx264",
                "-tune",
                "stillimage",
                "-pix_fmt",
                "yuv420p",
                "-c:a",
                "aac",
                "-shortest",
                str(clip_video),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        clip_paths.append(clip_video)

    concat_list = module_dir / "concat.txt"
    concat_list.write_text("\n".join(f"file '{path}'" for path in clip_paths), encoding="utf-8")
    silent_video = module_dir / "silent.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-f",
            "concat",
            "-safe",
            "0",
            "-i",
            str(concat_list),
            "-c",
            "copy",
            str(silent_video),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    output = VIDEO_DIR / f"{module.slug}.mp4"
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(silent_video),
            "-i",
            str(audio_path),
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-shortest",
            str(output),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    return output


def build_master_index() -> None:
    index = {
        "title": "UPSC Prelims Complete Pack",
        "folders": {
            "pdfs": [f"{m.slug}.pdf" for m in MODULES],
            "ppts": [f"{m.slug}.pptx" for m in MODULES],
            "videos": [f"{m.slug}.mp4" for m in MODULES],
        },
        "modules": [{"slug": m.slug, "title": m.title, "subtitle": m.subtitle} for m in MODULES],
    }
    (ROOT / "INDEX.json").write_text(json.dumps(index, indent=2), encoding="utf-8")

    readme = [
        "# UPSC Prelims Complete Pack",
        "",
        "All study material from your preparation plan is organized here:",
        "",
        "- `pdfs/` printable guides",
        "- `ppts/` presentation decks",
        "- `videos/` narrated slide videos for listen-and-watch revision",
        "",
        "## Contents",
        "",
    ]
    for module in MODULES:
        readme.append(f"### {module.title}")
        readme.append(f"- PDF: `pdfs/{module.slug}.pdf`")
        readme.append(f"- PPT: `ppts/{module.slug}.pptx`")
        readme.append(f"- Video: `videos/{module.slug}.mp4`")
        readme.append(f"- {module.subtitle}")
        readme.append("")
    (ROOT / "README.md").write_text("\n".join(readme), encoding="utf-8")


def main() -> None:
    ensure_dirs()
    print(f"Generating {len(MODULES)} modules...")
    for module in MODULES:
        print(f"  -> {module.slug}")
        build_pdf(module)
        build_ppt(module)
        build_video(module)
    build_master_index()
    print("Done.")
    print(f"PDFs:   {PDF_DIR}")
    print(f"PPTs:   {PPT_DIR}")
    print(f"Videos: {VIDEO_DIR}")


if __name__ == "__main__":
    main()
