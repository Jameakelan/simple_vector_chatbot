import tempfile
from pathlib import Path
from unittest import TestCase, mock

import simple_vector_chatbot.quickstart as quickstart


class QuickstartTests(TestCase):
    def test_ensure_vector_store_trains_when_missing(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            corpus_dir = Path(tmpdir, "corpus")
            corpus_dir.mkdir(parents=True, exist_ok=True)
            # minimal YAML so the directory is non-empty/realistic
            (corpus_dir / "sample.yml").write_text("categories: []\nconversations: []\n", encoding="utf-8")

            with mock.patch.object(quickstart, "VecTrainer") as vec_trainer:
                trainer_instance = vec_trainer.return_value
                trainer_instance.train.return_value = trainer_instance

                trained = quickstart.ensure_vector_store(
                    corpus_path=str(corpus_dir),
                    persist_dir=str(Path(tmpdir, "vec_chrom_db")),
                    skip_train=False,
                )

                self.assertTrue(trained)
                vec_trainer.assert_called_once_with(corpus_path=str(corpus_dir))
                trainer_instance.train.assert_called_once_with()

    def test_ensure_vector_store_skips_when_existing_and_flag_set(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            corpus_dir = Path(tmpdir, "corpus")
            corpus_dir.mkdir(parents=True, exist_ok=True)
            (corpus_dir / "sample.yml").write_text("categories: []\nconversations: []\n", encoding="utf-8")

            persist_dir = Path(tmpdir, "vec_chrom_db")
            persist_dir.mkdir()

            with mock.patch.object(quickstart, "VecTrainer") as vec_trainer:
                trained = quickstart.ensure_vector_store(
                    corpus_path=str(corpus_dir),
                    persist_dir=str(persist_dir),
                    skip_train=True,
                )

                self.assertFalse(trained)
                vec_trainer.assert_not_called()

    @mock.patch.object(quickstart, "Chatbot")
    @mock.patch.object(quickstart, "Gateway")
    @mock.patch.object(quickstart, "IntentClassifier")
    @mock.patch.object(quickstart, "UnknownTool")
    @mock.patch.object(quickstart, "ResponseTool")
    def test_build_chatbot_wiring(
        self,
        response_tool,
        unknown_tool,
        intent_classifier,
        gateway,
        chatbot,
    ):
        response_tool_instance = response_tool.return_value
        unknown_tool_instance = unknown_tool.return_value
        intent_classifier_instance = intent_classifier.return_value
        gateway_instance = gateway.return_value
        chatbot_instance = chatbot.return_value

        bot = quickstart.build_chatbot(
            corpus_path="app/data/corpus",
            default_response="fallback",
        )

        response_tool.assert_called_once_with(corpus_path="app/data/corpus")
        unknown_tool.assert_called_once_with(default_response="fallback")
        intent_classifier.assert_called_once_with(
            tools=[response_tool_instance],
            default_response="fallback",
            response_tool=response_tool_instance,
            unknown_tool=unknown_tool_instance,
        )
        gateway.assert_called_once_with(
            tools=[response_tool_instance],
            classifier=intent_classifier_instance,
            default_response="fallback",
        )
        chatbot.assert_called_once_with(
            tools=[response_tool_instance],
            default_response="fallback",
            gateway_adapter=gateway_instance,
        )
        self.assertIs(bot, chatbot_instance)
