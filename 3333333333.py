

##---step1
# import requests

# url = "https://hfut.yuketang.cn/openapi/v1/generate-token"
# headers = {
#     "Content-Type": "application/json"
# }
# data = { 
#     "appId": "1492406780549188096",
#     "appSecret": "bIpb77eZN71THyqWtvSOFFy25d0", 
#     "nonce": "Msl5Xv2tEy9Bssqel"
# }
# response = requests.post(url, json=data, headers=headers)
# print(response)
# if response.status_code == 200:
#     response_data = response.json()
#     if response_data["code"] == 0:
#         token = response_data["data"]["token"]
#         env = response_data["data"]["env"]
#         print(f"Token: {token}")
#         print(f"Env: {env}")
#     else:
#         print(response_data["message"])
# else:
#     print(response.status_code)


##--step 2
# import requests


# token = "eyJhbGciOiJSUzI1NiIsImtpZCI6ImF1dGhTZXJ2ZXIifQ.eyJqdGkiOiJKZnV1UnBrMTdnOHVzNGRzNm1kRzlBIiwiaWF0IjoxNzU1NzQ1NzI5LCJleHAiOjE3NTYwMDQ5MjksImlzcyI6Inh1ZXRhbmd4IiwidW5pdmVyc2l0eUlkIjoiaGpTc2U0YjI4IiwiYXBwSWQiOiIxNDkyNDA2NzgwNTQ5MTg4MDk2IiwicGxhdGZvcm0iOjMsImVudiI6Inlhbmd0c2UifQ.gthCUmx6_TIm58EieKmmZiGI-6iicmsSBPZxA9wMYveyFj4GySnG0vniX62u6Du3ZsM_DcfaqN8R1AQbsKo0O4U1A83flqwObHXJkm8c1zS9dJ14KcD7D4JRoLkLyJEPEjKP8bsniBX-EGhKipcEbF5cYBIbECUAZ9X-qTdq_YGoBMc6lAi-T4VqYmzFLu4Y8CGajWPEFZ8sMl87yNCfPgtZvMgaQR2omcaFAWmqye0YRq_ss4Gtec925aFfSrkUzY9V_bZiLykv48rGKaV3uWrSYo2zxu_oL7L-VtVJRHMmesXq6rMxoYNISgiLwIpI75cEQcyU54TPmYm3DtKlJQ"
# env = "yangtse"
# model_data = {
#   "modelName": "qwen2.5_72",
#   "registryUrl": "http://123.183.193.192:10087",
#   "apiKey": "dianzixinxi0819",
# }
# headers = {
#     'Authorization': f'Bearer {token}',  
#     'X-ENV': env,  
#     'Content-Type': 'application/json'
# }
# url = "https://hfut.yuketang.cn//openapi/v1/modify-model"
# response = requests.post(url, json=model_data, headers=headers)
# print(response)