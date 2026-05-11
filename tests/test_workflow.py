from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from research_writing_agent.workflow import WritingWorkflow


ROOT = Path(__file__).resolve().parents[1]


class WorkflowTest(unittest.TestCase):
    def test_demo_workflow_generates_all_sections(self) -> None:
        workflow = WritingWorkflow(
            knowledge_dir=ROOT / "data" / "sample_knowledge",
            template_path=ROOT / "data" / "templates" / "project_application.json",
        )
        result = workflow.run("工程科研资料智能写作与任务协同 Agent")
        self.assertEqual(len(result.drafts), 6)
        self.assertTrue(result.todo_items)
        self.assertTrue(result.findings)
        self.assertTrue(any(draft.evidences for draft in result.drafts))

    def test_export_outputs_files(self) -> None:
        workflow = WritingWorkflow(
            knowledge_dir=ROOT / "data" / "sample_knowledge",
            template_path=ROOT / "data" / "templates" / "project_application.json",
        )
        result = workflow.run("工程科研资料智能写作与任务协同 Agent")
        with tempfile.TemporaryDirectory() as tmp:
            paths = workflow.export(result, Path(tmp))
            self.assertTrue(paths["markdown"].exists())
            self.assertTrue(paths["docx"].exists())
            self.assertTrue(paths["run_log"].exists())


if __name__ == "__main__":
    unittest.main()

