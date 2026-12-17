# 发布到 GitHub

当前目录已经是一个本地 Git 仓库，并已完成首次提交。由于执行环境无法访问 `github.com`，网页授权与 `git push` 均被阻断，因此需要在能访问 GitHub 的终端完成最后一步。

## 方式 A：Git 推送（推荐）

1. 在 GitHub 网页新建仓库：
   - Repository name：`yijianclass-仪器工作原理-skill`
   - Visibility：Public
   - 不要勾选 Initialize this repository with a README / .gitignore / license。
2. 在本机能访问 GitHub 的终端执行：

```bash
cd "<本目录的绝对路径>"
bash push-to-github.sh
```

脚本会提示输入 GitHub 用户名，然后设置 `origin` 并推送 `main` 分支。

如果不想用脚本，也可以手动执行：

```bash
cd "<本目录的绝对路径>"
git branch -M main
git remote remove origin 2>/dev/null || true
git remote add origin "https://github.com/<你的GitHub用户名>/yijianclass-仪器工作原理-skill.git"
git push -u origin main
```

## 方式 B：通过 API 上传（本机只需访问 api.github.com）

如果本机可访问 `api.github.com` 但不能访问 `github.com`，可提供 GitHub classic PAT（`repo` 权限）给执行代理，由代理创建仓库并通过 Contents API 上传文件。

Fine-grained token 需要至少：
- Metadata：read
- Contents：read and write

若由本人手动创建空仓库，只需 Contents 读写权限即可。

## 提交身份说明

本地提交使用中性身份 `WorkBuddy <workbuddy@localhost>`，避免写入真实邮箱。若要以本人身份显示，可在推送前执行：

```bash
git config user.name "你的 GitHub 用户名"
git config user.email "你的 GitHub 邮箱"
git commit --amend --no-edit
```

## 发布后验证

```bash
git remote -v
git status -sb
```

GitHub 仓库应包含：

```text
README.md
SKILL.md
PUSH.md
push-to-github.sh
.gitignore
assets/teardown-template.html
references/*.md
scripts/*.py
```
