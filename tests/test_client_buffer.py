import unittest

from client_buffer import Client_Buffer


class TestClientBuffer(unittest.TestCase):
    def test_buffer_writer_waits_for_a_complete_bulk_response(self):
        buffer = Client_Buffer()

        self.assertIsNone(buffer.buffer_writer(b"$5\r\nhe"))
        self.assertEqual(buffer.buffer_writer(b"llo\r\n"), b"$5\r\nhello\r\n")

    def test_buffer_writer_handles_multiple_responses(self):
        buffer = Client_Buffer()

        self.assertEqual(buffer.buffer_writer(b"+PONG\r\n:1\r\n"), b"+PONG\r\n")
        self.assertEqual(buffer.buffer_writer(b""), b":1\r\n")

    def test_buffer_writer_handles_null_bulk_response(self):
        buffer = Client_Buffer()

        self.assertEqual(buffer.buffer_writer(b"$-1\r\n"), b"$-1\r\n")

    def test_buffer_writer_rejects_invalid_response_type(self):
        buffer = Client_Buffer()

        with self.assertRaisesRegex(ValueError, "Unsupported RESP response type"):
            buffer.buffer_writer(b"?value\r\n")
