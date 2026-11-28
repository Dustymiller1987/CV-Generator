import json
import os
import unittest
from io import BytesIO
from unittest.mock import patch
from urllib.error import HTTPError

from ai_writer import AIConfigurationError, AIServiceError, improve_cv, write_cover_letter


class AIWriterTests(unittest.TestCase):
    def test_missing_api_key_is_reported(self):
        with patch.dict(os.environ, {"GEMINI_API_KEY": ""}):
            with self.assertRaises(AIConfigurationError):
                write_cover_letter({}, "Developer")

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch(
        "ai_writer.urlopen",
        side_effect=HTTPError(
            "https://generativelanguage.googleapis.com",
            401,
            "Unauthorized",
            {},
            BytesIO(b'{"error":{"message":"Invalid API key"}}'),
        ),
    )
    def test_provider_http_error_includes_status_and_response_body(
        self, mocked_urlopen
    ):
        with self.assertRaises(AIServiceError) as error:
            improve_cv({}, "Developer")

        self.assertIn("401", str(error.exception))
        self.assertIn("Invalid API key", str(error.exception))

    @patch.dict(
        os.environ,
        {"GEMINI_API_KEY": "test-key", "GEMINI_MODEL": "gemini-test"},
    )
    @patch("ai_writer.urlopen")
    def test_cover_letter_uses_gemini_generate_content(self, mocked_urlopen):
        mocked_urlopen.return_value = BytesIO(
            b'{"candidates":[{"content":{"parts":[{"text":"A tailored letter."}]}}]}'
        )

        result = write_cover_letter(
            {"name": "Alex", "experience": "Retail assistant"},
            "Support Analyst",
            "Example Co",
            "Help customers resolve issues.",
            "Keep it concise.",
        )

        self.assertEqual(result, "A tailored letter.")
        request = mocked_urlopen.call_args.args[0]
        self.assertEqual(
            request.full_url,
            "https://generativelanguage.googleapis.com/v1beta/models/"
            "gemini-test:generateContent",
        )
        self.assertEqual(request.get_header("X-goog-api-key"), "test-key")
        mocked_urlopen.assert_called_once_with(request, timeout=90)
        payload = json.loads(request.data.decode("utf-8"))
        user_content = json.loads(payload["contents"][0]["parts"][0]["text"])
        self.assertEqual(user_content["job_title"], "Support Analyst")
        self.assertEqual(user_content["candidate_cv"]["experience"], "Retail assistant")
        self.assertIn("systemInstruction", payload)

    @patch.dict(os.environ, {"GEMINI_API_KEY": "test-key"})
    @patch("ai_writer.urlopen")
    def test_cv_improvement_requires_all_expected_text_fields(self, mocked_urlopen):
        mocked_urlopen.return_value = BytesIO(
            b'{"candidates":[{"content":{"parts":[{"text":"{\\"summary\\":'
            b'\\"Summary\\",\\"experience\\":\\"Experience\\",'
            b'\\"skills\\":\\"Writing\\"}"}]}}]}'
        )

        result = improve_cv({"experience": "Original"}, "Writer")

        self.assertEqual(
            result,
            {
                "summary": "Summary",
                "experience": "Experience",
                "skills": "Writing",
            },
        )
        request = mocked_urlopen.call_args.args[0]
        payload = json.loads(request.data.decode("utf-8"))
        self.assertEqual(
            payload["generationConfig"]["responseMimeType"],
            "application/json",
        )

if __name__ == "__main__":
    unittest.main()
