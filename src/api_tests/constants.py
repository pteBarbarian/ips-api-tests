# Настройки новой помпы на учебном стенде, ммоль/л.
BLOCK_THRESHOLD = 2.8
STEP = 0.1
BELOW_THRESHOLD = round(BLOCK_THRESHOLD - STEP, 1)
ABOVE_THRESHOLD = round(BLOCK_THRESHOLD + STEP, 1)
GLUCOSE_UNIT = "mmol/L"
