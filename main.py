import flet as ft
import datetime
import urllib.parse

def main(page: ft.Page):
    # 1. 모바일 최적화 설정
    page.title = "현장 통합 관리 시스템"
    page.theme_mode = ft.ThemeMode.LIGHT
    # 하단 겹침 방지를 위해 바닥(bottom) 여백을 100으로 넉넉히 줌
    page.padding = ft.padding.only(top=15, left=15, right=15, bottom=100) 

    # 2. 기본 데이터 초기화
    all_members = [
        "김상필", "김영진", "정재훈", "김형태", "박기현", "정대천", "박재수", 
        "김길태", "김강훈", "정동구", "김지성", "김성진", "안영길", "김학연", 
        "김정훈", "이봉헌", "김진효", "박승일", "김원정"
    ]
    
    member_status = {m: {"team": "대기", "vehicle": "미배정", "remark": ""} for m in all_members}
    history_records = []

    # 💾 스마트폰 환경 완벽 호환 저장소 (client_storage 사용)
    try:
        saved_data = page.client_storage.get("app_data")
        if saved_data:
            all_members = saved_data.get("all_members", all_members)
            raw_status = saved_data.get("member_status", member_status)
            for k, v in raw_status.items():
                if "remark" not in v: v["remark"] = ""
            member_status = raw_status
            history_records = saved_data.get("history_records", history_records)
    except Exception as e:
        print("불러오기 오류:", e)

    def save_data_to_file():
        try:
            page.client_storage.set("app_data", {
                "all_members": all_members,
                "member_status": member_status,
                "history_records": history_records
            })
        except Exception as e:
            print("저장 오류:", e)

    current_editing = [None] 
    current_path = ["home"] 
    team_view_mode = {"1팀": "summary", "2팀": "summary", "3팀": "summary"}

    view_container = ft.Column(scroll=ft.ScrollMode.AUTO, expand=True)

    # ==========================================
    # 네비게이션 함수
    # ==========================================
    def go_home(e):
        current_path[0] = "home"
        refresh_view()

    def go_to(e):
        target = e.control.data
        current_path[0] = target
        if target in team_view_mode:
            team_view_mode[target] = "summary"
        refresh_view()

    # ==========================================
    # 팝업 1: 배정 변경 (비고란 추가)
    # ==========================================
    dialog_title = ft.Text("인원 상세 정보", weight=ft.FontWeight.BOLD)
    team_dd = ft.Dropdown(label="팀 선택", options=[ft.dropdown.Option(t) for t in ["대기", "1팀", "2팀", "3팀"]])
    veh_dd = ft.Dropdown(label="차량 선택", options=[ft.dropdown.Option(v) for v in ["미배정", "스타렉스", "2.5톤", "3.5톤", "기타"]])
    remark_in = ft.TextField(label="비고 (차량번호 등)", hint_text="예: 22노3321")

    def close_manage_dlg(e):
        manage_dialog.open = False
        page.update()

    def save_changes(e):
        name = current_editing[0]
        if name:
            member_status[name]["team"] = team_dd.value
            member_status[name]["vehicle"] = veh_dd.value
            member_status[name]["remark"] = remark_in.value
            if team_dd.value == "대기": 
                member_status[name]["vehicle"] = "미배정"
            save_data_to_file()
        manage_dialog.open = False
        refresh_view()

    manage_dialog = ft.AlertDialog(
        title=dialog_title,
        content=ft.Column([team_dd, veh_dd, remark_in], tight=True, spacing=15),
        actions=[
            ft.TextButton("취소", on_click=close_manage_dlg),
            ft.ElevatedButton("저장", on_click=save_changes, bgcolor=ft.colors.BLUE, color=ft.colors.WHITE)
        ]
    )
    page.overlay.append(manage_dialog)

    def open_manage_dialog(e):
        name = e.control.data
        current_editing[0] = name
        dialog_title.value = f"[{name}] 관리"
        team_dd.value = member_status[name]["team"]
        veh_dd.value = member_status[name]["vehicle"]
        remark_in.value = member_status[name].get("remark", "")
        manage_dialog.open = True
        page.update()

    # ==========================================
    # 팝업 2: 날짜/시간 설정 (숫자 터치 방식)
    # ==========================================
    m_in = ft.TextField(value=str(datetime.datetime.now().month), width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)
    d_in = ft.TextField(value=str(datetime.datetime.now().day), width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)
    sh_in = ft.TextField(value="08", width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)
    sm_in = ft.TextField(value="00", width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)
    eh_in = ft.TextField(value="17", width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)
    em_in = ft.TextField(value="00", width=60, text_align=ft.TextAlign.CENTER, keyboard_type=ft.KeyboardType.NUMBER)

    def close_time_dlg(e):
        time_dialog.open = False
        page.update()

    def confirm_save(e):
        target = current_path[0]
        m_list = [{"name": m, "vehicle": member_status[m]["vehicle"], "remark": member_status[m]["remark"]} 
                  for m in all_members if member_status[m]["team"] == target]
        
        history_records.append({
            "date": f"{m_in.value}월 {d_in.value}일",
            "time": f"{sh_in.value}:{sm_in.value} ~ {eh_in.value}:{em_in.value}",
            "team": target, 
            "members": m_list 
        })
        save_data_to_file()
        time_dialog.open = False
        current_path[0] = "기록"
        refresh_view()

    time_dialog = ft.AlertDialog(
        title=ft.Text("작업 일정 확정", weight=ft.FontWeight.BOLD),
        content=ft.Column([
            ft.Text("📅 날짜 (월/일)"),
            ft.Row([m_in, ft.Text("월"), d_in, ft.Text("일")], alignment=ft.MainAxisAlignment.CENTER),
            ft.Divider(),
            ft.Text("⏰ 시작 시간 (시/분)"),
            ft.Row([sh_in, ft.Text(":"), sm_in], alignment=ft.MainAxisAlignment.CENTER),
            ft.Text("⏳ 종료 시간 (시/분)"),
            ft.Row([eh_in, ft.Text(":"), em_in], alignment=ft.MainAxisAlignment.CENTER),
        ], tight=True, horizontal_alignment=ft.CrossAxisAlignment.CENTER),
        actions=[
            ft.TextButton("취소", on_click=close_time_dlg),
            ft.ElevatedButton("기록 저장", on_click=confirm_save, bgcolor=ft.colors.GREEN, color=ft.colors.WHITE)
        ]
    )
    page.overlay.append(time_dialog)

    # ==========================================
    # 스마트폰 전용 복사 및 메일 전송
    # ==========================================
    def copy_text(e, record):
        txt = "이름\t차량\t비고\n"
        for m in record["members"]:
            txt += f"{m['name']}\t{m['vehicle']}\t{m['remark']}\n"
        
        def close_copy(e): 
            copy_dlg.open = False
            page.update()

        copy_dlg = ft.AlertDialog(
            title=ft.Text("텍스트를 길게 눌러 복사하세요", size=16),
            content=ft.TextField(value=txt, multiline=True, read_only=True, min_lines=5),
            actions=[ft.TextButton("닫기", on_click=close_copy)]
        )
        page.overlay.append(copy_dlg)
        copy_dlg.open = True
        page.update()

    def send_to_gmail(e, record):
        to = "ym2@yme.co.kr"
        sub = f"[배정현황] {record['date']} {record['team']}"
        body = f"일시: {record['date']} ({record['time']})\n\n[명단]\n이름 | 차량 | 비고\n"
        body += "-"*20 + "\n"
        for m in record["members"]:
            body += f"{m['name']} | {m['vehicle']} | {m['remark']}\n"
        
        # 스마트폰 운영체제 메일 앱 자동 호출 규격
        gmail_link = f"mailto:{to}?subject={urllib.parse.quote(sub)}&body={urllib.parse.quote(body)}"
        page.launch_url(gmail_link)

    # ==========================================
    # 메인 화면 그리기
    # ==========================================
    def refresh_view():
        view_container.controls.clear()
        mode = current_path[0]

        if mode == "home":
            view_container.controls.append(ft.Text("🏢 현장 관리 메인", size=26, weight=ft.FontWeight.BOLD))
            view_container.controls.append(ft.Divider())
            
            menu_list = [
                ("⚙️ 전체 인원 관리", "설정", ft.colors.BLUE_GREY_800, ft.icons.SETTINGS),
                ("🛠️ 1팀 작업 배정", "1팀", ft.colors.BLUE_700, ft.icons.GROUP),
                ("🛠️ 2팀 작업 배정", "2팀", ft.colors.GREEN_700, ft.icons.GROUP),
                ("🛠️ 3팀 작업 배정", "3팀", ft.colors.ORANGE_700, ft.icons.GROUP),
                ("📁 작업 기록 확인", "기록", ft.colors.PURPLE_700, ft.icons.LIST_ALT)
            ]
            
            for t, target, color, icon in menu_list:
                btn = ft.ElevatedButton(
                    text=t, icon=icon, data=target, bgcolor=color, color=ft.colors.WHITE, 
                    width=400, height=65, on_click=go_to
                )
                view_container.controls.append(btn)
                view_container.controls.append(ft.Container(height=8))

        else:
            view_container.controls.append(
                ft.Row([
                    ft.ElevatedButton("🏠 홈으로", on_click=go_home, bgcolor=ft.colors.GREY_200, color=ft.colors.BLACK),
                    ft.Text(f"현재 메뉴: {mode}", weight=ft.FontWeight.BOLD)
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN)
            )
            view_container.controls.append(ft.Divider())

            if mode == "설정":
                new_name_field = ft.TextField(label="새 팀원 이름", expand=True)
                def add_person(e):
                    name = new_name_field.value.strip()
                    if name and name not in all_members:
                        all_members.append(name)
                        member_status[name] = {"team": "대기", "vehicle": "미배정", "remark": ""}
                        save_data_to_file()
                        new_name_field.value = ""
                        refresh_view()
                
                view_container.controls.append(ft.Row([new_name_field, ft.ElevatedButton("추가", on_click=add_person)]))
                view_container.controls.append(ft.Divider())

                for t in ["대기", "1팀", "2팀", "3팀"]:
                    view_container.controls.append(ft.Text(f"■ {t}", weight=ft.FontWeight.BOLD))
                    grid = ft.Row(wrap=True, spacing=10)
                    for m in [n for n, s in member_status.items() if s["team"] == t]:
                        grid.controls.append(ft.ElevatedButton(m, data=m, width=82, height=82, on_click=open_manage_dialog))
                    view_container.controls.append(grid)
                    view_container.controls.append(ft.Divider())

            elif mode in ["1팀", "2팀", "3팀"]:
                if team_view_mode[mode] == "summary":
                    view_container.controls.append(ft.Text(f"📋 {mode} 현황", size=22, weight=ft.FontWeight.BOLD))
                    for v in ["미배정", "스타렉스", "2.5톤", "3.5톤", "기타"]:
                        m_list = [m for m in all_members if member_status[m]["team"] == mode and member_status[m]["vehicle"] == v]
                        v_col = ft.Column([
                            ft.Text(f"{v} ({len(m_list)}명)", weight=ft.FontWeight.BOLD, color=ft.colors.BLUE if v!="미배정" else ft.colors.RED),
                            ft.Text(", ".join([f"{m}({member_status[m]['remark']})" if member_status[m]['remark'] else m for m in m_list]) if m_list else "없음")
                        ])
                        view_container.controls.append(ft.Container(
                            content=v_col, padding=10, border=ft.border.all(1, ft.colors.GREY_300), border_radius=10, margin=ft.padding.only(bottom=10)
                        ))
                    
                    def go_edit(e): 
                        team_view_mode[mode] = "edit"
                        refresh_view()
                    def open_time(e):
                        time_dialog.open = True
                        page.update()
                        
                    view_container.controls.append(ft.ElevatedButton("🛠️ 배정 수정", width=400, height=50, on_click=go_edit))
                    view_container.controls.append(ft.ElevatedButton("✅ 확정 및 저장", bgcolor=ft.colors.GREEN, color=ft.colors.WHITE, width=400, height=50, on_click=open_time))
                else:
                    def go_summary(e): 
                        team_view_mode[mode] = "summary"
                        refresh_view()
                        
                    view_container.controls.append(ft.ElevatedButton("⬅️ 뒤로가기", bgcolor=ft.colors.YELLOW_200, color=ft.colors.BLACK, on_click=go_summary))
                    grid = ft.Row(wrap=True, spacing=10)
                    for m in [m for m in all_members if member_status[m]["team"] == mode]:
                        btn_txt = f"{m}\n({member_status[m]['vehicle']})"
                        grid.controls.append(ft.ElevatedButton(btn_txt, data=m, width=82, height=82, on_click=open_manage_dialog))
                    view_container.controls.append(grid)

            elif mode == "기록":
                view_container.controls.append(ft.Text("📁 저장된 기록", size=22, weight=ft.FontWeight.BOLD))
                if not history_records:
                    view_container.controls.append(ft.Text("아직 확정된 기록이 없습니다.", color=ft.colors.GREY))
                
                for r in reversed(history_records):
                    dt = ft.DataTable(
                        border=ft.border.all(1, ft.colors.GREY_400),
                        columns=[
                            ft.DataColumn(ft.Text("이름", weight=ft.FontWeight.BOLD)), 
                            ft.DataColumn(ft.Text("차량", weight=ft.FontWeight.BOLD)), 
                            ft.DataColumn(ft.Text("비고", weight=ft.FontWeight.BOLD))
                        ],
                        rows=[
                            ft.DataRow(cells=[
                                ft.DataCell(ft.Text(m['name'])), 
                                ft.DataCell(ft.Text(m['vehicle'] if m['vehicle']!="미배정" else "")), 
                                ft.DataCell(ft.Text(m['remark']))
                            ]) for m in r["members"]
                        ]
                    )
                    
                    tile = ft.ExpansionTile(
                        title=ft.Text(f"📌 {r['date']} | {r['team']}", weight=ft.FontWeight.BOLD),
                        subtitle=ft.Text(r['time'], size=12),
                        controls=[
                            ft.Container(
                                content=ft.Column([
                                    ft.Row([dt], scroll=ft.ScrollMode.AUTO), 
                                    ft.Container(height=10),
                                    ft.Row([
                                        ft.ElevatedButton("복사", icon=ft.icons.CONTENT_COPY, on_click=lambda e, rec=r: copy_text(e, rec)),
                                        ft.ElevatedButton("메일전송", icon=ft.icons.EMAIL, bgcolor=ft.colors.RED_600, color=ft.colors.WHITE, on_click=lambda e, rec=r: send_to_gmail(e, rec))
                                    ], alignment=ft.MainAxisAlignment.END)
                                ]), padding=10
                            )
                        ]
                    )
                    view_container.controls.append(tile)

        page.update()

    page.add(view_container)
    refresh_view()

ft.app(target=main)
