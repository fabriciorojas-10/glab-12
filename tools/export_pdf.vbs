Set fs = CreateObject("Scripting.FileSystemObject")
Set app = CreateObject("Word.Application")
app.DisplayAlerts = 0
Set doc = app.Documents.Open(fs.GetAbsolutePathName(WScript.Arguments(0)), False, True)
doc.Repaginate
WScript.Echo "paginas " & doc.ComputeStatistics(2)
doc.ExportAsFixedFormat fs.GetAbsolutePathName(WScript.Arguments(1)), 17
doc.Close False
