import sys
# from Excel_GUI.chessServer import run_chess_in_excel
from Web_GUI.httpServer import run_chess_in_browser
EXCEL_GUI = 'EXCEL_GUI'
WEB_GUI = 'WEB_GUI'
if __name__ == '__main__':
    args = sys.argv
    if len(args) == 2:
        if args[1] == EXCEL_GUI:
            run_chess_in_excel()
        elif args[1] == WEB_GUI:
            run_chess_in_browser()
        else:
            raise Exception("expecting type of user interface('%s' or '%s')" % (EXCEL_GUI, WEB_GUI))
    else:
        raise Exception("expecting type of user interface as an argument ('%s' or '%s')" % (EXCEL_GUI, WEB_GUI))