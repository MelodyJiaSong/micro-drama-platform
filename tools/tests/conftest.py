def pytest_configure(config):
    config.addinivalue_line("markers", "single_review: 使用正式名册，每项一位独立审稿人，运行时随被测会话选择")
