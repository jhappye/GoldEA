#property strict

input string ApiBaseUrl = "http://127.0.0.1:8000";
input string ApiToken = "change_me_mt5_token";
input int PollSeconds = 60;
input double LotSize = 0.01;
input int Slippage = 30;

string lastSignal = "";
datetime lastPoll = 0;

string ExtractString(string json, string key)
{
   string pattern = "\"" + key + "\":\"";
   int start = StringFind(json, pattern);
   if(start < 0) return "";
   start += StringLen(pattern);
   int finish = StringFind(json, "\"", start);
   if(finish < 0) return "";
   return StringSubstr(json, start, finish - start);
}

double ExtractNumber(string json, string key)
{
   string pattern = "\"" + key + "\":";
   int start = StringFind(json, pattern);
   if(start < 0) return 0.0;
   start += StringLen(pattern);

   int finish = start;
   while(finish < StringLen(json))
   {
      ushort c = StringGetCharacter(json, finish);
      if((c >= '0' && c <= '9') || c == '.' || c == '-')
         finish++;
      else
         break;
   }

   string n = StringSubstr(json, start, finish - start);
   return StringToDouble(n);
}

bool FetchSignal(string &signal, double &entry, double &sl, double &tp)
{
   string url = ApiBaseUrl + "/mt5/signal?token=" + ApiToken;
   char post[];
   char result[];
   string headers;
   int timeout = 5000;

   int code = WebRequest("GET", url, "", timeout, post, result, headers);
   if(code <= 0)
   {
      Print("WebRequest failed: ", GetLastError());
      return false;
   }

   string body = CharArrayToString(result);
   signal = ExtractString(body, "signal");
   entry = ExtractNumber(body, "entry");
   sl = ExtractNumber(body, "stop_loss");
   tp = ExtractNumber(body, "target");

   return signal != "";
}

void ExecuteTrade(string signal, double sl, double tp)
{
   if(signal == "BUY")
   {
      if(PositionSelect(_Symbol)) return;
      MqlTradeRequest req;
      MqlTradeResult res;
      ZeroMemory(req);
      ZeroMemory(res);
      req.action = TRADE_ACTION_DEAL;
      req.symbol = _Symbol;
      req.type = ORDER_TYPE_BUY;
      req.volume = LotSize;
      req.price = SymbolInfoDouble(_Symbol, SYMBOL_ASK);
      req.sl = sl;
      req.tp = tp;
      req.deviation = Slippage;
      req.type_filling = ORDER_FILLING_IOC;
      OrderSend(req, res);
      Print("BUY sent. Retcode=", res.retcode);
   }
   else if(signal == "SELL")
   {
      if(PositionSelect(_Symbol)) return;
      MqlTradeRequest req;
      MqlTradeResult res;
      ZeroMemory(req);
      ZeroMemory(res);
      req.action = TRADE_ACTION_DEAL;
      req.symbol = _Symbol;
      req.type = ORDER_TYPE_SELL;
      req.volume = LotSize;
      req.price = SymbolInfoDouble(_Symbol, SYMBOL_BID);
      req.sl = sl;
      req.tp = tp;
      req.deviation = Slippage;
      req.type_filling = ORDER_FILLING_IOC;
      OrderSend(req, res);
      Print("SELL sent. Retcode=", res.retcode);
   }
}

int OnInit()
{
   EventSetTimer(PollSeconds);
   Print("GoldAIConnector started.");
   return(INIT_SUCCEEDED);
}

void OnDeinit(const int reason)
{
   EventKillTimer();
}

void OnTimer()
{
   if(TimeCurrent() - lastPoll < PollSeconds) return;
   lastPoll = TimeCurrent();

   string signal;
   double entry = 0.0, sl = 0.0, tp = 0.0;
   if(!FetchSignal(signal, entry, sl, tp)) return;

   if(signal != lastSignal)
   {
      Print("New Signal: ", signal, " entry=", entry, " sl=", sl, " tp=", tp);
      lastSignal = signal;
      ExecuteTrade(signal, sl, tp);
   }
}
