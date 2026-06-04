import upstox_client
apiInstance = upstox_client.HistoryV3Api()
try:
    response = apiInstance.get_intra_day_candle_data("NSE_EQ|256265", "minutes", "1")
    print(response)
except Exception as e:
    print("Exception when calling HistoryV3Api->get_intra_day_candle_data: %s\n" % e)