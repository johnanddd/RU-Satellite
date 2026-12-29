## -----------------
# email_services.py


import os
from turtle import reset
import requests
import time
import sqlite3
import random


os.system("cls")


# This function pings the CSP API and returns the JSON file
# for all the classes in a specific subject.
def get_csp_info(subject_number, params, session):

    params["subject"] = subject_number

    try:
        response = session.post(
            "https://sims.rutgers.edu/csp/sectionsLookup.json",
            params=params,
            timeout=30
        )

        print(f"Server returned status: {response.status_code}")

        if response.status_code != 200:
            print(
                f"ERROR: Rutgers returned status "
                f"{response.status_code}."
            )
            return None

        try:
            return response.json()

        except ValueError:
            print("ERROR: Failed to get JSON response.")
            return None

    except requests.RequestException as error:
        print(
            f"ERROR: An error occurred while making "
            f"the request: {error}"
        )
        return None

# add camden and newark sections

# This function takes the messy JSON and stores
# organized information for each section.
def retrieve_section_data(
    section_info_storage,
    json_data,
    counted_sections
):

    course_offerings = json_data.get(
        "courseOfferings",
        []
    )

    for course in course_offerings:

        course_title = course.get(
            "fullTitle",
            "Unknown Course"
        )

        offering_unit = course.get(
            "offeringUnit",
            {}
        )

        course_data = course.get(
            "course",
            {}
        )

        course_school = offering_unit.get(
            "code",
            "N/A"
        )

        course_subject = course_data.get(
            "subject",
            "N/A"
        )

        course_number = course_data.get(
            "number",
            "N/A"
        )

        course_id = (
            f"{course_school}:"
            f"{course_subject}:"
            f"{course_number}"
        )

        for section in course.get("sections", []):

            section_id = section.get(
                "registrationIndex"
            )

            # Skip sections that do not have a registration index.
            if not section_id:
                continue

            counted_sections += 1

            instructors_data = section.get(
                "instructors",
                []
            )

            instructor_names = []

            for instructor in instructors_data:

                instructor_name = instructor.get(
                    "name"
                )

                if instructor_name:
                    instructor_names.append(
                        instructor_name
                    )

            if len(instructor_names) == 0:
                section_instructors = "N/A"

            elif len(instructor_names) == 1:
                section_instructors = (
                    instructor_names[0]
                )

            else:
                section_instructors = (
                    instructor_names
                )

            section_info = {
                "Course Code": course_id,
                "Course Title": course_title,
                "Instructor(s)": section_instructors
            }

            section_info_storage[
                section_id
            ] = section_info

    print(f"Counted Sections: {counted_sections}")

    return section_info_storage, counted_sections


# Deletes the old database table and creates a fresh one.
def initialize_course_database():

    with sqlite3.connect(
        "course_data.db"
    ) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            DROP TABLE IF EXISTS course_sections
        """)

        cursor.execute("""
            CREATE TABLE course_sections (
                registration_index TEXT PRIMARY KEY,
                course_code TEXT NOT NULL,
                course_title TEXT NOT NULL,
                instructors TEXT NOT NULL
            )
        """)

        connection.commit()

    print("-----------------------------------")
    print("Fresh course database created.")
    print("-----------------------------------")


# Saves one subject's section data immediately.
def save_subject_data(subject_section_data):

    with sqlite3.connect(
        "course_data.db"
    ) as connection:

        cursor = connection.cursor()

        for section_id, section_info in (
            subject_section_data.items()
        ):

            instructors = section_info[
                "Instructor(s)"
            ]

            if isinstance(instructors, list):
                instructors = ", ".join(
                    instructors
                )

            cursor.execute("""
                INSERT INTO course_sections (
                    registration_index,
                    course_code,
                    course_title,
                    instructors
                )
                VALUES (?, ?, ?, ?)

                ON CONFLICT(registration_index)
                DO UPDATE SET
                    course_code = excluded.course_code,
                    course_title = excluded.course_title,
                    instructors = excluded.instructors
            """, (
                section_id,
                section_info["Course Code"],
                section_info["Course Title"],
                instructors
            ))

        connection.commit()

    print(
        f"Saved {len(subject_section_data)} "
        f"sections to course_data.db."
    )


# Lets you test section lookups using the SQLite database.
def display_section_info(section_entered):

    with sqlite3.connect(
        "course_data.db"
    ) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                course_code,
                course_title,
                instructors
            FROM course_sections
            WHERE registration_index = ?
        """, (
            section_entered,
        ))

        section = cursor.fetchone()

    if section is None:
        print("That section was not found.")
        return

    course_code, course_title, instructors = section

    print(f"Course Code: {course_code}")
    print(f"Course Title: {course_title}")
    print(f"Instructor(s): {instructors}")


reset_database = True

# -----------------------------
# Important Instructions Below
# -----------------------------

# go to csp and 
# how to access: fn + f12 on csp, then copy Fetch command and copy as Bash
# Note that we then convert bash to curl for cookies
# use https://curlconverter.com/

# python course_data_creator.py

# --------------------------------

def main():

    cookies = {
    'JSESSIONID': '6096D80CD35035705A2AC88981CB6F10.jvm1-tc8',
    'fpestid': 'jGssuSlVsT_yGQU2pVkQ8-gvqqr0zX9OY26bA2yHBa52wuk96tqK-_PMMs4TP6RBDr08ZQ',
    'BCSessionID': '6b49e930-fbcf-4900-afa5-dafd816fa957',
    '_ga_NQ7HLJ30E3': 'GS2.1.s1788278926$o1$g0$t1788278932$j54$l0$h0',
    '_ga_BP2QLK56N3': 'GS2.1.s1790711647$o1$g1$t1790711669$j38$l0$h0',
    '_ga_287D0ZK0WR': 'GS2.2.s1791570451$o1$g0$t1791570451$j60$l0$h0',
    '_ga_F78K85ZPMG': 'GS2.1.s1791830269$o1$g1$t1791831660$j60$l0$h0',
    '_ga_LGEQN89JC7': 'GS2.1.s1792175221$o1$g0$t1792175225$j56$l0$h0',
    '_ga_M6FS8HG1PG': 'GS2.1.s1792348401$o4$g0$t1792348403$j58$l0$h0',
    '_ga_B6BCKQE1XW': 'GS2.1.s1793492830$o3$g1$t1793492847$j43$l0$h0',
    '_ga_N90882N2TY': 'GS2.1.s1794537181$o1$g1$t1794537200$j41$l0$h0',
    '_ga_QNY9B4GYMW': 'GS2.1.s1794711886$o4$g0$t1794711886$j60$l0$h0',
    '_ga_0Y72NY5FWW': 'GS2.1.s1795123831$o3$g1$t1795123911$j52$l0$h0',
    '_ga_X0KVTZTCGR': 'GS2.1.s1795123831$o3$g1$t1795123911$j52$l0$h0',
    '_ga_KMRD2XMMJR': 'GS2.1.s1795399842$o5$g0$t1795399842$j60$l0$h0',
    '_ga_TQZDBHW7YF': 'GS2.1.s1795625713$o1$g0$t1795625713$j60$l0$h0',
    '_uetvid': 'fb56f490e8f011f1be68b1010951e6bc',
    '_fbp': 'fb.1.1795625713419.145102357632223126',
    '_ga_6YFRMM93VL': 'GS2.1.s1795625712$o1$g1$t1795625713$j59$l0$h0',
    '_ga_DVCN4VQT8D': 'GS2.1.s1795625716$o3$g0$t1795625719$j57$l0$h0',
    '_vwo_uuid_v2': 'D36EF976C6418EF1D6C3ACFD23E392462|ee86871ef7b91df4fa1438c5c9eb27f2',
    '_vis_opt_s': '1%7C',
    '_vwo_uuid': 'D36EF976C6418EF1D6C3ACFD23E392462',
    '_vwo_ds': '3%3Aa_0%2Ct_0%3A0%241796624943%3A56.3802782%3A%3A%3A827_0%2C826_0%3A%2C',
    '_gcl_aw': 'GCL.1796624946.Cj0KCQiArNTYBhCTARIsAFDons-0vGkIDLK02Vzgbm-Q6U8SU570-_ZW3k2j5UXCCTZ4jgU3WRv2rJgaAmmsEALw_wcB',
    '_gcl_gs': '2.1.k1$i1796624943$u238750164',
    'prism_612148886': 'ba3885a4-2303-44e4-8c91-d1468117eb93',
    '_ce.s': 'v~c8182c80ede02e4d8bfd88aa7597a8c027fe7229~vir~new~lva~1796624945327~vpv~0~v11.cs~409962~v11.s~803e85b0-f207-11f1-8de1-8d2c68be64b7~v11.vs~c8182c80ede02e4d8bfd88aa7597a8c027fe7229~v11.sla~1796624945551~v11.ws~1~v11.wr~1~v11.ss~1796624945559~v11ls~803e85b0-f207-11f1-8de1-8d2c68be64b7~vdva~1796687999999~v11e~1~v11nv~0~lcw~1796625004727',
    '_ga_6R1J6Y8ELF': 'GS2.1.s1796624945$o1$g1$t1796625011$j60$l0$h0',
    '_ga_BX1K5ZWW25': 'GS2.1.s1796624945$o1$g1$t1796625011$j60$l0$h0',
    '_ga_36BMR3ZE98': 'GS2.1.s1796655365$o4$g0$t1796655365$j60$l0$h0',
    '_ga_EVHZ2DN4EF': 'GS2.1.s1796655365$o4$g0$t1796655365$j60$l0$h0',
    '_ga_322KQSFXHK': 'GS2.1.s1796655366$o2$g1$t1796655469$j27$l0$h0',
    '_clck': '1n6ud3q%5E2%5Egbt%5E0%5E2435',
    '_ga_5N674NLBQ5': 'GS2.1.s1796707630$o1$g0$t1796707633$j57$l0$h0',
    '_ga_6HQVYQ38G0': 'GS2.2.s1796707333$o1$g1$t1796707899$j60$l0$h0',
    'EssUserTrk': '8e486e09.66268d032129a',
    '_ga': 'GA1.2.157568130.1786837935',
    'cf_clearance': 'ClNlPoc2EHTIsXbxRZQXw2WmUEnt0OicJ3MU93znrjH_iHBauNdVXAo9Y2qgigtJLNDMpUqTSuTFPXvaZEPPwpFgoaIRoUW0uRy785jgqxmwEYc3xcsejknneC2TJ_KLhOQk-gqvvSyqzYdwzwaHO7VWGEb2ItOZpNQqrca1dU9rw7-NHKswuFzaMfVQu09swGB2CQn5n4Lt4j5XLKEt4Su-fYN06qhVQ4TuH9Mjc-qJ66UbEFeKt5JWiy2LFgvl1TGJ_mRPoclWy_mro3k_qGT36OyxjWXaXimYFhdGmLwobbeszju4V74agX4x9tO1VMq-ryjosADMQTdoqHrddckJfI0YTGPtwOHV6w3zrYQoJeS6Cgqd9HqMJ6FDMJpnhW8yiD0oDjp6zBv1XbaZhX_DM0HXuNPnrHlcytu1JflBerHxNKU6vgxFECF3-xS3ywwaS5Er_pea2FJrAgB2qtMjXkHGfDYdmZhSBPSjhVZR09EdRNDb_J9yGPqazPK-RTg9_UViWzMCUIGr9iVX5GDxHLLKR9tD3lPx_OYEoMRRzeoNgi766Y7OLIz1IaH9MlgPaJPEX29ebj6t67qT2KGqHoo_EkVAE2KpDiG_Oa4ZWIuas6awp0CbT8TREeQFTd5pwPOEsjJ83iE7LSKW0kZX3TRUjH8qPzk6HYlVpaL6R8Aj_nm26hVIC87tXNPNXg-FDQF4nS4-wee6dTOmWknBAB4YsJ8UxIWh2a_TKIqC5YM4o1vt1UFxMLfvAdRQ2SPVk2x0hb28NkWyO8l3_00BUjsbBBglC00wQaEgPMIKmpLJIQkm6ScgRy6BRPGNhlpgibk9PDAdGRqQljTVNNNcfbk-QztjviO4XH5BSa9OkYydA-3LN8Vxc5eu4b0rXmadZea0nS5Kic-zMyTzznHShuVejQNofkunbxO4IkQ6epAYuWa_q6SvPH1F5jC-FitWwdC9KosAVoc6E2JWTbc1uFkNgZaMVirtJ1mbwnN28Alak4GySJEazs27Xff0_yVqYCIjfCWkCr8z3HLg9RODgP6G5BCVP3HBDXlAijZqvKrbGDZ3Khwm5f3Spz84ZC0B',
    '_ga_0335RGQXJE': 'GS2.1.s1798174502$o34$g1$t1798174502$j60$l0$h0',
    'sims-webreg': '1139547564.20480.0000',
    'sims-csp': '1139547564.20480.0000',
    }

    headers = {
        'Accept': '*/*',
        'Accept-Language': 'en-US,en;q=0.9',
        'Connection': 'keep-alive',
        # 'Content-Length': '0',
        'Content-Type': 'application/x-www-form-urlencoded',
        'Origin': 'https://sims.rutgers.edu',
        'Referer': 'https://sims.rutgers.edu/csp/builder.htm?semester=12027',
        'Sec-Fetch-Dest': 'empty',
        'Sec-Fetch-Mode': 'cors',
        'Sec-Fetch-Site': 'same-origin',
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/159.0.0.0 Safari/537.36',
        'X-Requested-With': 'XMLHttpRequest',
        'sec-ch-ua': '"Google Chrome";v="159", "Not/A)Brand";v="8", "Chromium";v="159"',
        'sec-ch-ua-mobile': '?0',
        'sec-ch-ua-platform': '"Windows"',
        # 'Cookie': 'JSESSIONID=6096D80CD35035705A2AC88981CB6F10.jvm1-tc8; fpestid=jGssuSlVsT_yGQU2pVkQ8-gvqqr0zX9OY26bA2yHBa52wuk96tqK-_PMMs4TP6RBDr08ZQ; BCSessionID=6b49e930-fbcf-4900-afa5-dafd816fa957; _ga_NQ7HLJ30E3=GS2.1.s1788278926$o1$g0$t1788278932$j54$l0$h0; _ga_BP2QLK56N3=GS2.1.s1790711647$o1$g1$t1790711669$j38$l0$h0; _ga_287D0ZK0WR=GS2.2.s1791570451$o1$g0$t1791570451$j60$l0$h0; _ga_F78K85ZPMG=GS2.1.s1791830269$o1$g1$t1791831660$j60$l0$h0; _ga_LGEQN89JC7=GS2.1.s1792175221$o1$g0$t1792175225$j56$l0$h0; _ga_M6FS8HG1PG=GS2.1.s1792348401$o4$g0$t1792348403$j58$l0$h0; _ga_B6BCKQE1XW=GS2.1.s1793492830$o3$g1$t1793492847$j43$l0$h0; _ga_N90882N2TY=GS2.1.s1794537181$o1$g1$t1794537200$j41$l0$h0; _ga_QNY9B4GYMW=GS2.1.s1794711886$o4$g0$t1794711886$j60$l0$h0; _ga_0Y72NY5FWW=GS2.1.s1795123831$o3$g1$t1795123911$j52$l0$h0; _ga_X0KVTZTCGR=GS2.1.s1795123831$o3$g1$t1795123911$j52$l0$h0; _ga_KMRD2XMMJR=GS2.1.s1795399842$o5$g0$t1795399842$j60$l0$h0; _ga_TQZDBHW7YF=GS2.1.s1795625713$o1$g0$t1795625713$j60$l0$h0; _uetvid=fb56f490e8f011f1be68b1010951e6bc; _fbp=fb.1.1795625713419.145102357632223126; _ga_6YFRMM93VL=GS2.1.s1795625712$o1$g1$t1795625713$j59$l0$h0; _ga_DVCN4VQT8D=GS2.1.s1795625716$o3$g0$t1795625719$j57$l0$h0; _vwo_uuid_v2=D36EF976C6418EF1D6C3ACFD23E392462|ee86871ef7b91df4fa1438c5c9eb27f2; _vis_opt_s=1%7C; _vwo_uuid=D36EF976C6418EF1D6C3ACFD23E392462; _vwo_ds=3%3Aa_0%2Ct_0%3A0%241796624943%3A56.3802782%3A%3A%3A827_0%2C826_0%3A%2C; _gcl_aw=GCL.1796624946.Cj0KCQiArNTYBhCTARIsAFDons-0vGkIDLK02Vzgbm-Q6U8SU570-_ZW3k2j5UXCCTZ4jgU3WRv2rJgaAmmsEALw_wcB; _gcl_gs=2.1.k1$i1796624943$u238750164; prism_612148886=ba3885a4-2303-44e4-8c91-d1468117eb93; _ce.s=v~c8182c80ede02e4d8bfd88aa7597a8c027fe7229~vir~new~lva~1796624945327~vpv~0~v11.cs~409962~v11.s~803e85b0-f207-11f1-8de1-8d2c68be64b7~v11.vs~c8182c80ede02e4d8bfd88aa7597a8c027fe7229~v11.sla~1796624945551~v11.ws~1~v11.wr~1~v11.ss~1796624945559~v11ls~803e85b0-f207-11f1-8de1-8d2c68be64b7~vdva~1796687999999~v11e~1~v11nv~0~lcw~1796625004727; _ga_6R1J6Y8ELF=GS2.1.s1796624945$o1$g1$t1796625011$j60$l0$h0; _ga_BX1K5ZWW25=GS2.1.s1796624945$o1$g1$t1796625011$j60$l0$h0; _ga_36BMR3ZE98=GS2.1.s1796655365$o4$g0$t1796655365$j60$l0$h0; _ga_EVHZ2DN4EF=GS2.1.s1796655365$o4$g0$t1796655365$j60$l0$h0; _ga_322KQSFXHK=GS2.1.s1796655366$o2$g1$t1796655469$j27$l0$h0; _clck=1n6ud3q%5E2%5Egbt%5E0%5E2435; _ga_5N674NLBQ5=GS2.1.s1796707630$o1$g0$t1796707633$j57$l0$h0; _ga_6HQVYQ38G0=GS2.2.s1796707333$o1$g1$t1796707899$j60$l0$h0; EssUserTrk=8e486e09.66268d032129a; _ga=GA1.2.157568130.1786837935; cf_clearance=ClNlPoc2EHTIsXbxRZQXw2WmUEnt0OicJ3MU93znrjH_iHBauNdVXAo9Y2qgigtJLNDMpUqTSuTFPXvaZEPPwpFgoaIRoUW0uRy785jgqxmwEYc3xcsejknneC2TJ_KLhOQk-gqvvSyqzYdwzwaHO7VWGEb2ItOZpNQqrca1dU9rw7-NHKswuFzaMfVQu09swGB2CQn5n4Lt4j5XLKEt4Su-fYN06qhVQ4TuH9Mjc-qJ66UbEFeKt5JWiy2LFgvl1TGJ_mRPoclWy_mro3k_qGT36OyxjWXaXimYFhdGmLwobbeszju4V74agX4x9tO1VMq-ryjosADMQTdoqHrddckJfI0YTGPtwOHV6w3zrYQoJeS6Cgqd9HqMJ6FDMJpnhW8yiD0oDjp6zBv1XbaZhX_DM0HXuNPnrHlcytu1JflBerHxNKU6vgxFECF3-xS3ywwaS5Er_pea2FJrAgB2qtMjXkHGfDYdmZhSBPSjhVZR09EdRNDb_J9yGPqazPK-RTg9_UViWzMCUIGr9iVX5GDxHLLKR9tD3lPx_OYEoMRRzeoNgi766Y7OLIz1IaH9MlgPaJPEX29ebj6t67qT2KGqHoo_EkVAE2KpDiG_Oa4ZWIuas6awp0CbT8TREeQFTd5pwPOEsjJ83iE7LSKW0kZX3TRUjH8qPzk6HYlVpaL6R8Aj_nm26hVIC87tXNPNXg-FDQF4nS4-wee6dTOmWknBAB4YsJ8UxIWh2a_TKIqC5YM4o1vt1UFxMLfvAdRQ2SPVk2x0hb28NkWyO8l3_00BUjsbBBglC00wQaEgPMIKmpLJIQkm6ScgRy6BRPGNhlpgibk9PDAdGRqQljTVNNNcfbk-QztjviO4XH5BSa9OkYydA-3LN8Vxc5eu4b0rXmadZea0nS5Kic-zMyTzznHShuVejQNofkunbxO4IkQ6epAYuWa_q6SvPH1F5jC-FitWwdC9KosAVoc6E2JWTbc1uFkNgZaMVirtJ1mbwnN28Alak4GySJEazs27Xff0_yVqYCIjfCWkCr8z3HLg9RODgP6G5BCVP3HBDXlAijZqvKrbGDZ3Khwm5f3Spz84ZC0B; _ga_0335RGQXJE=GS2.1.s1798174502$o34$g1$t1798174502$j60$l0$h0; sims-webreg=1139547564.20480.0000; sims-csp=1139547564.20480.0000',
    }

    params = {
        'semester': '12027',
        'campus': 'NB',
        'levelOfStudy': 'U',
        'subject': '014',
    }

    subject_numbers = [
        "907", # Academic and Student Development
        "010", # Accounting
        "011", # Administrative Studies
        "016", # African Studies
        "013", # African, Middle Eastern, and South Asian Languages and Literatures
        "014", # Africana Studies
        "019", # Agricultural Business and Food Systems
        "035", # Agricultural and Natural Resource Management
        "020", # Agriculture and Food Systems
        "047", # Alcohol Studies
        "050", # American Studies
        "067", # Animal Science
        "070", # Anthropology
        "074", # Arabic Languages
        "078", # Armenian
        "080", # Art
        "081", # Art
        "082", # Art History
        "090", # Arts and Sciences
        "098", # Asian Studies
        "115", # Biochemistry
        "117", # Bioenvironmental Engineering
        "119", # Biological Sciences
        "122", # Biomathematics
        "125", # Biomedical Engineering
        "126", # Biotechnology
        "136", # Business Analytics and Information Technology
        "140", # Business Law
        "146", # Cell Biology and Neuroscience
        "158", # Chemical Biology
        "155", # Chemical and Biochemical Engineering
        "160", # Chemistry
        "165", # Chinese
        "175", # Cinema Studies
        "170", # City and Regional Planning
        "180", # Civil and Environmental Engineering
        "190", # Classics
        "185", # Cognitive Science
        "192", # Communication
        "189", # Communication and Media Studies
        "193", # Community Health Outreach
        "195", # Comparative Literature
        "198", # Computer Science
        "202", # Criminal Justice
        "203", # Dance
        "206", # Dance
        "207", # Dance Education
        "219", # Data Science
        "216", # Ecology, Evolution and Natural Resources
        "220", # Economics
        "300", # Education
        "364", # Educational Opportunity Fund
        "332", # Electrical and Computer Engineering
        "355", # English - Composition and Writing
        "351", # English - Creative Writing
        "354", # English - Film Studies
        "358", # English - Literature
        "359", # English - Theories and Methods
        "356", # English as a Second Language
        "370", # Entomology
        "382", # Entrepreneurship
        "573", # Environmental Planning and Design
        "374", # Environmental Policy, Institutions and Behavior
        "375", # Environmental Sciences
        "381", # Environmental Studies
        "015", # Environmental and Biological Sciences
        "373", # Environmental and Business Economics
        "522", # Ethics in Business Environment
        "360", # European Studies
        "377", # Exercise Science
        "211", # Filmmaking
        "390", # Finance
        "400", # Food Science
        "420", # French
        "440", # General Engineering
        "447", # Genetics
        "450", # Geography
        "460", # Geological Sciences
        "470", # German
        "490", # Greek
        "489", # Greek, Modern
        "501", # Health Administration
        "505", # Hindi
        "510", # History
        "508", # History - Africa, Asia, Latin America
        "512", # History - American
        "506", # History - General/Comparative
        "525", # Honors Program
        "533", # Human Resource Management
        "540", # Industrial and Systems Engineering
        "547", # Information Technology and Informatics
        "557", # Interdisciplinary - Mason Gross
        "554", # Interdisciplinary Studies
        "556", # Interdisciplinary Studies - Arts and Sciences
        "558", # International Studies
        "560", # Italian
        "565", # Japanese
        "563", # Jewish Studies
        "567", # Journalism and Media Studies
        "574", # Korean
        "575", # Labor Studies
        "550", # Landscape Architecture
        "580", # Latin
        "590", # Latin American Studies
        "595", # Latino and Hispanic Caribbean Studies
        "607", # Leadership Skills
        "615", # Linguistics
        "620", # Management
        "624", # Management and Work
        "628", # Marine Sciences
        "630", # Marketing
        "635", # Materials Science and Engineering
        "640", # Mathematics
        "650", # Mechanical and Aerospace Engineering
        "652", # Medical Ethics and Policy
        "660", # Medical Technology
        "667", # Medieval Studies
        "670", # Meteorology
        "680", # Microbiology
        "685", # Middle Eastern and Islamic Studies
        "690", # Military Education, Air Force
        "691", # Military Education, Army
        "692", # Military Education, Navy
        "694", # Molecular Biology and Biochemistry
        "700", # Music
        "701", # Music, Applied
        "705", # Nursing
        "709", # Nutritional Sciences
        "713", # Organizational Leadership
        "723", # Persian
        "715", # Pharmaceutical Chemistry
        "721", # Pharmaceutics
        "718", # Pharmacology, Cellular and Molecular
        "720", # Pharmacy
        "725", # Pharmacy Practice and Administration
        "730", # Philosophy
        "745", # Physician Assistant
        "750", # Physics
        "776", # Plant Science
        "775", # Policy, Health, and Administration
        "787", # Polish
        "790", # Political Science
        "810", # Portuguese
        "830", # Psychology
        "843", # Public Administration and Management
        "832", # Public Health
        "833", # Public Policy
        "851", # Real Estate
        "840", # Religion
        "860", # Russian
        "902", # SEBS Internship
        "888", # Sexualities Studies
        "904", # Social Justice
        "910", # Social Work
        "920", # Sociology
        "940", # Spanish
        "955", # Sport Management
        "960", # Statistics
        "959", # Study Abroad
        "799", # Supply Chain and Marketing Science
        "965", # Theater
        "966", # Theater Arts
        "973", # Turkish
        "971", # Urban Planning and Design
        "988", # Women's, Gender, and Sexuality Studies
        "991", # World Languages
]

    session = requests.Session()
    session.headers.update(headers)
    session.cookies.update(cookies)

    counted_sections = 0

    # Reset the database once before downloading subjects.
    if reset_database:
        initialize_course_database()

    for position, subject_number in enumerate(
        subject_numbers
    ):

        print("-----------------------------------")
        print(
            f"Loading subject {subject_number} "
            f"({position + 1}/{len(subject_numbers)})"
        )

        json_data = get_csp_info(
            subject_number,
            params,
            session
        )

        if json_data is not None:

            # This dictionary contains only the
            # current subject's sections.
            subject_section_data = {}

            (
                subject_section_data,
                counted_sections
            ) = retrieve_section_data(
                subject_section_data,
                json_data,
                counted_sections
            )

            # Save this subject immediately.
            save_subject_data(
                subject_section_data
            )

            print(
                f"Subject {subject_number} "
                f"successfully saved."
            )

        else:
            print(
                f"Subject {subject_number} failed."
            )

        if position < len(subject_numbers) - 1:
            sleep_time = random.uniform(9,11)
            print(f"Waiting {sleep_time} seconds...")
            time.sleep(sleep_time)

    session.close()

    print("-----------------------------------")
    print(
        f"Finished downloading "
        f"{counted_sections} sections."
    )
    print("-----------------------------------")

    # Optional database testing loop.
    while True:

        section_entered = input(
            "Enter a section index, or type end: "
        ).strip()

        if section_entered.lower() == "end":
            break

        display_section_info(
            section_entered
        )


if __name__ == "__main__":
    main()