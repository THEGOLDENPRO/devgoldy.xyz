import typing
from typing import Literal, Any

import os
import random
from pyromark import Markdown
from fastapi_tailwind import tailwind
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.requests import Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from starlette.exceptions import HTTPException

from .config import Config
from .blog_api import BlogAPI
from .anime_api import AnimeAPI
from .routers import blogs, linkers
from .http_client import HTTPClient
from .markdown import MarkdownSections
from .context_builder import PageContextBuilder
from .CAIPIRINHA_CAIPIRINHA_WHOOOO_YEEEAAAAHHH import CAIPIRINHA_CAIPIRINHA_WHOOOO_YEEEAAAAHHH_or_http_exception

from . import constants, __version__

__all__ = ("app",)

ROOT_PATH = os.environ.get("ROOT_PATH", "") # Like: /aghpb/v1

static_files = StaticFiles(directory = "static")

@asynccontextmanager
async def lifespan(_: FastAPI):
    # Compile tailwind css.
    popen = tailwind.compile(
        output_stylesheet_path = str(static_files.directory) + "/output.css",
        tailwind_stylesheet_path = "./input.css",
        watch = constants.DEBUG,
    )

    yield

    popen.terminate()

app = FastAPI(
    docs_url = None,
    redoc_url = None,
    root_path = ROOT_PATH,
    version = __version__,
    lifespan = lifespan
)

app.include_router(blogs.router)
app.include_router(linkers.router)

http_client = HTTPClient()
basic_markdown = Markdown()
config = Config(constants.CONFIG_PATH)
templates = Jinja2Templates(directory = "./templates")
markdown_sections = MarkdownSections(basic_markdown, debug_mode = constants.DEBUG)

blog_api = BlogAPI()
anime_api = AnimeAPI(username = constants.MAL_USERNAME)

HOME_EMBED_IMAGES = [
    "/images/clouds_1.webp",
    "/images/lain_building_computer.jpg"
]

@app.get("/")
async def index(request: Request, mode: Literal["legacy", "stable"] = constants.DEFAULT_HOME_MODE):
    config_data = await config.get_config()
    blog_posts = await blog_api.get_blog_posts(http_client, limit = 8)

    context = PageContextBuilder(
        request,
        name = "Home",
        description = "My main website.",
        image_url = random.choice(HOME_EMBED_IMAGES)
    )

    status_msg = None

    status = config_data.get("status")

    if status is not None:
        status_msg = basic_markdown.html(status)

    projects = config_data.get(
        "projects",
        [
            {
                "name": "Wait what",
                "description": "there seems to be nothing here :(",
                "git": "https://cdn.devgoldy.xyz/ricky.webm"
            }
        ]
    )

    for index in range(len(projects)):
        url = projects[index]["link"]
        image_url = projects[index].get("image")

        if image_url is None and "https://github.com" in url:
            git_url = url
            split_git_url = git_url.split("/")

            git_user = split_git_url[-2]
            repo_name = split_git_url[-1]

            image_url = "https://opengraph.githubassets.com/d6e56308869b44ec6a37a53b7735b6d5bdd7131635f70cae050baf0197620f3a" \
                f"/{git_user}/{repo_name}"

        projects[index]["image"] = typing.cast(str, image_url)

    about_me_content = markdown_sections.get_section_html("about_me")

    return templates.TemplateResponse(
        request,
        name = "legacy_index.html" if mode == "legacy" else "index.html",
        context = {
            "status": status_msg,
            "about_me_content": about_me_content,
            "blog_posts": blog_posts,
            "anime_list": await anime_api.get_anime_status(http_client) if mode == "legacy" else [],
            "open_source_projects": projects,

            **context.data
        }
    )

@app.get("/privacy")
async def privacy(request: Request):
    with open("./markdown/privacy_policy.md") as file:
        privacy_policy_content = basic_markdown.html(file.read())

    context = PageContextBuilder(
        request, 
        name = "Privacy Policy", 
        description = "Privacy policy for everything under devgoldy.xyz.", 
        theme_colour = "#ff6817"
    )

    edit_date = privacy_policy_content.split("<p>", 2)[1].split("</p>", 1)[0]
    content = privacy_policy_content.split("</blockquote>", 1)[1]

    return templates.TemplateResponse(
        request,
        name = "privacy_policy.html",
        context = {
            "edit_date": edit_date,
            "privacy_policy": content,

            **context.data
        }
    )

@app.get("/mopping-girl")
@app.get("/give-mopping-girl-a-salary")
async def mopping_girl(request: Request):
    context = PageContextBuilder(
        request, 
        name = "Give mopping girl a salary!", 
        description = "It's unacceptable that mopping girl does not have a salary, click to find out how long she's been working. 💀", 
        image_url = "/images/mopping_girl.gif", 
        theme_colour = "#009e05"
    )

    return templates.TemplateResponse(
        request,
        name = "give_mg_salary.html",
        context = typing.cast(dict[str, Any], context.data)
    )

@app.get("/favicon.ico")
async def favicon():
    return RedirectResponse("./images/rikka.png") # You saw it, didn't you...

@app.get("/nya") # 😺 meow
async def status(request: Request):
    return {
        "version": __version__
    }

@app.exception_handler(HTTPException)
async def custom_http_exception_handler(request: Request, exception: HTTPException):
    return await CAIPIRINHA_CAIPIRINHA_WHOOOO_YEEEAAAAHHH_or_http_exception(request, exception)

app.mount("/", static_files)