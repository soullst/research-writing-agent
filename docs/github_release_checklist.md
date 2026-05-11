# GitHub 上线清单

## 1. 本地检查

```bash
PYTHONPATH=src python3 -m unittest discover -s tests
PYTHONPATH=src python3 -m research_writing_agent.cli demo
```

检查输出：

- `outputs/demo/申报书初稿.md`
- `outputs/demo/申报书初稿.docx`
- `outputs/demo/run_log.json`

## 2. 仓库初始化

```bash
git init
git add README.md LICENSE pyproject.toml .gitignore .github src data docs tests CONTRIBUTING.md SECURITY.md
git commit -m "feat: initial research writing agent MVP"
```

## 3. 创建 GitHub 仓库

推荐仓库名：

- `research-writing-agent`
- `engineering-research-writing-agent`
- `proposal-writing-agent`

如果使用 GitHub CLI：

```bash
gh repo create research-writing-agent --public --source=. --remote=origin --push
```

如果使用网页创建仓库：

```bash
git remote add origin git@github.com:<your-name>/research-writing-agent.git
git branch -M main
git push -u origin main
```

## 4. 上线前注意

- 不要提交真实企业申报材料、涉密项目资料或内部路径。
- `outputs/` 已加入 `.gitignore`，生成结果默认不提交。
- 样例知识库应使用脱敏数据。
- GitHub Actions 会运行 unittest 和 demo smoke test。

