
Attribute VB_Name = "RefreshDashboard"
Option Explicit

' Presentation-layer automation only.
' Python remains the source of portfolio and risk calculations.
' This macro updates status fields only; it does not rebuild the dashboard.
' Meeting the initial observation threshold does not establish
' statistical reliability.

Public Sub RefreshDashboard()

    Dim ws As Worksheet
    Dim dataWs As Worksheet
    Dim observations As Long
    Dim thresholdMet As Boolean
    Dim statusRow As Long
    Dim lastRow As Long
    Dim r As Long

    On Error GoTo CleanFail

    Application.ScreenUpdating = False

    Set ws = ThisWorkbook.Worksheets("Dashboard")
    Set dataWs = ThisWorkbook.Worksheets("Data_Inputs")

    ' Update dashboard timestamp.
    ws.Range("B2").Value = Now
    ws.Range("B2").NumberFormat = "yyyy-mm-dd hh:mm:ss"

    ' Validate and read observation count.
    If Not IsNumeric(ws.Range("B19").Value) Then
        Err.Raise vbObjectError + 100, , _
            "Dashboard observation count is not numeric."
    End If

    observations = CLng(ws.Range("B19").Value)

    If observations < 0 Then
        Err.Raise vbObjectError + 102, , _
            "Dashboard observation count cannot be negative."
    End If

    ' Assess the initial observation threshold only.
    thresholdMet = (observations >= 250)

    ' Update dashboard threshold indicator.
    ws.Range("B20").Value = IIf(thresholdMet, "YES", "NO")

    ' Locate the corresponding Data_Inputs record by label.
    lastRow = dataWs.Cells(dataWs.Rows.Count, "A").End(xlUp).Row
    statusRow = 0

    For r = 1 To lastRow
        If CStr(dataWs.Cells(r, "A").Value) = _
            "Minimum Observation Threshold Met" Then

            statusRow = r
            Exit For

        End If
    Next r

    If statusRow = 0 Then
        Err.Raise vbObjectError + 101, , _
            "Minimum Observation Threshold Met row was not found."
    End If

    ' Update threshold status.
    dataWs.Cells(statusRow, "B").Value = thresholdMet
    dataWs.Cells(statusRow, "C").Value = "Boolean"

    dataWs.Cells(statusRow, "F").Value = IIf( _
        thresholdMet, _
        "Initial observation threshold met; statistical reliability not established", _
        "Insufficient observations")

    ' Restore Excel settings and confirm completion.
    Application.ScreenUpdating = True

    MsgBox _
        "Dashboard timestamp and initial observation threshold status refreshed." _
        & vbCrLf & vbCrLf _
        & "Meeting the threshold does not establish statistical reliability.", _
        vbInformation

    Exit Sub

CleanFail:

    Application.ScreenUpdating = True

    MsgBox _
        "Dashboard refresh failed: " & Err.Description, _
        vbExclamation

End Sub
