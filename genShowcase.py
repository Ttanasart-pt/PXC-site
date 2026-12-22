import os
import shutil
import time
import subprocess
import json5

scrDir = os.path.realpath(__file__)
scrDir = os.path.dirname(scrDir)

templatePath = os.path.join(scrDir, "__showcase_template.html")
listPath     = os.path.join(scrDir, "__showcase_list.html")
gridPath     = os.path.join(scrDir, "__showcase_grid.html")
targetPath   = os.path.join(scrDir, "showcase.html")

showcaseDir  = os.path.join(scrDir, "showcase")

imgFormat = [".png", ".jpg", ".gif"]

testiFormat = '''
<div class="testimonial">
    {{BLOCKS}}
</div>
'''

testiBlock = '''
<div class="block">
    <div class="comment"><p>{{COMMENT}}</p></div>
    <div class="author"><p>{{AUTHOR}}</p></div>
</div>
'''

def generate_showcases():
    with open(templatePath, "r") as f:
        templateContent = f.read()

    with open(listPath, "r") as f:
        listContent = f.read()

    with open(gridPath, "r") as f:
        gridContent = f.read()

    content  = templateContent
    projects = os.listdir(showcaseDir)
    projects.sort(key=lambda x: os.path.getctime(os.path.join(showcaseDir, x)), reverse=True)

    projectsList = ""
    projectsGrid = ""

    for project in projects:
        if project.startswith("__"):
            continue

        projectPath = os.path.join(showcaseDir, project)
        if not os.path.isdir(projectPath):
            continue

        infoPath = f"{showcaseDir}/{project}/info.json"
        if not os.path.exists(infoPath):
            continue

        with open(infoPath, "r") as f:
            info = json5.load(f)

        thumbnailUrl = f"showcase/{project}/thumbnail.png"

        title  = info.get("title", "")
        ptype  = info.get("type", "")
        author = info.get("author", "")
        desc   = info.get("desc", "")
        link   = info.get("link", "")
        tests  = info.get("testimonials", [])

        if(ptype == "Game"):
            screenShots = ""
            screenShotDir = f"{showcaseDir}/{project}/screenshots"
            if os.path.exists(screenShotDir):
                scrs = os.listdir(screenShotDir)
                for s in scrs:
                    if any(s.endswith(ext) for ext in imgFormat):
                        screenShots += f'<img class="preview" src="showcase/{project}/screenshots/{s}" alt="">\n'

            desc = desc.replace("\n", "<br>")

            if tests:
                blocks = ""
                for t in tests:
                    blocks += testiBlock.replace("{{COMMENT}}", t.get("comment", "")).replace("{{AUTHOR}}", t.get("author", ""))
                desc += "<br>"
                desc += testiFormat.replace("{{BLOCKS}}", blocks)

            projectStr = listContent
            projectStr = projectStr.replace("{{THUMBNAIL}}", thumbnailUrl)
            projectStr = projectStr.replace("{{TITLE}}", title)
            projectStr = projectStr.replace("{{TYPE}}", ptype)
            projectStr = projectStr.replace("{{AUTHOR}}", author)
            projectStr = projectStr.replace("{{DESC}}", desc)
            projectStr = projectStr.replace("{{LINK}}", link)
            projectStr = projectStr.replace("{{SCREENSHOTS}}", screenShots)
            projectsList += projectStr + "\n"

        elif ptype == "image":
            imagesDir = f"{showcaseDir}/{project}/images"
            thumbnail = ""
            if os.path.exists(imagesDir):
                srcs = os.listdir(imagesDir)
                for s in srcs:
                    if any(s.endswith(ext) for ext in imgFormat):
                        thumbnail = f"{project}/images/{s}"
                        break

            projectStr = gridContent
            projectStr = projectStr.replace("{{PROJECT_THUMBNAIL}}", thumbnail or f"{project}/thumbnail.png")
            projectStr = projectStr.replace("{{PROJECT_NAME}}", title)
            projectStr = projectStr.replace("{{PROJECT_AUTHOR}}", author)
            projectStr = projectStr.replace("{{CONTENT_URL}}", link)
            projectsGrid += projectStr + "\n"
        
    content = content.replace("{{CONTENT_LIST}}", projectsList)
    content = content.replace("{{CONTENT_GRID}}", projectsGrid)

    with open(targetPath, "w") as f:
        f.write(content)

    subprocess.run(["git", "add", "."], cwd=scrDir)
    subprocess.run(["git", "commit", "-m", "Auto push from gen.py"], cwd=scrDir)
    subprocess.run(["git", "push"], cwd=scrDir)

def main():
    generate_showcases()

if __name__ == "__main__":
    main()