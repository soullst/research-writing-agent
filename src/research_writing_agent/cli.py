from __future__ import annotations

import argparse
from pathlib import Path

from .config import WorkflowConfig
from .workflow import WritingWorkflow


PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_TOPIC = "工程科研资料智能写作与任务协同 Agent"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Research writing agent CLI")
    sub = parser.add_subparsers(dest="command", required=True)

    demo = sub.add_parser("demo", help="Run bundled demo")
    demo.add_argument("--out", type=Path, default=PROJECT_ROOT / "outputs" / "demo")

    generate = sub.add_parser("generate", help="Generate proposal draft")
    generate.add_argument("--topic", required=True)
    generate.add_argument("--knowledge", type=Path, default=PROJECT_ROOT / "data" / "sample_knowledge")
    generate.add_argument("--template", type=Path, default=PROJECT_ROOT / "data" / "templates" / "project_application.json")
    generate.add_argument("--out", type=Path, required=True)
    generate.add_argument("--top-k", type=int, default=5)
    generate.add_argument("--max-review-rounds", type=int, default=1)
    return parser


def main() -> None:
    args = build_parser().parse_args()
    if args.command == "demo":
        run_generate(
            topic=DEFAULT_TOPIC,
            knowledge=PROJECT_ROOT / "data" / "sample_knowledge",
            template=PROJECT_ROOT / "data" / "templates" / "project_application.json",
            out=args.out,
            top_k=5,
            max_review_rounds=1,
        )
    elif args.command == "generate":
        run_generate(
            topic=args.topic,
            knowledge=args.knowledge,
            template=args.template,
            out=args.out,
            top_k=args.top_k,
            max_review_rounds=args.max_review_rounds,
        )


def run_generate(topic: str, knowledge: Path, template: Path, out: Path, top_k: int, max_review_rounds: int) -> None:
    workflow = WritingWorkflow(
        knowledge_dir=knowledge,
        template_path=template,
        config=WorkflowConfig(top_k=top_k, max_review_rounds=max_review_rounds),
    )
    result = workflow.run(topic)
    paths = workflow.export(result, out)
    print(f"Topic: {topic}")
    for name, path in paths.items():
        print(f"{name}: {path}")
    print(f"sections: {len(result.drafts)}")
    print(f"findings: {len(result.findings)}")
    print(f"todo_items: {len(result.todo_items)}")


if __name__ == "__main__":
    main()

