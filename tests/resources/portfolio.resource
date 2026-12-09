*** Settings ***
Documentation       Keywords and locators for the portfolio site tests.
Library             Browser    timeout=10s    auto_closing_level=SUITE
Library             OperatingSystem
Library             ../libraries/LinkChecker.py


*** Variables ***
${BASE_URL}             https://ashishanshoo.github.io
${HEADLESS}             ${TRUE}
${NAME}                 Ashish Sharma
${PHONE_DIGITS}         919815887272
${EMAIL}                ashisharmanshoo.27@gmail.com
${LINKEDIN_URL}         https://www.linkedin.com/in/qaengineer-ashish-sharma
&{DESKTOP}              width=1280    height=800
&{PHONE}                width=390    height=844

# Locators
${HERO_NAME}            css=header.hero h1
${HERO_PHOTO}           css=header.hero img.avatar
${THEME_TOGGLE}         id=theme
${CV_BUTTON}            css=header.hero a.btn.primary
${WEB3_CV_BUTTON}       css=#contact a[href="Ashish_Sharma_CV_Web3.pdf"]
${CALL_BUTTON}          css=header.hero a.btn.call
${CALL_NUMBER}          css=header.hero a.btn.call .call-num
${WHATSAPP_BUTTON}      css=header.hero a[href^="https://wa.me/"]
${EMAIL_BUTTON}         css=header.hero a[href^="mailto:"]
${LINKEDIN_BUTTON}      css=header.hero a[href*="linkedin.com"]


*** Keywords ***
Open Portfolio
    [Documentation]    Opens the site in a fresh browser context of the given size.
    [Arguments]    ${viewport}=${DESKTOP}
    New Context    viewport=${viewport}    acceptDownloads=${TRUE}
    New Page    ${BASE_URL}/
    Get Text    ${HERO_NAME}    ==    ${NAME}

Start Browser
    New Browser    chromium    headless=${HEADLESS}

Download Should Be A Real PDF
    [Documentation]    Clicks a download button and checks the saved file is a non-trivial PDF.
    [Arguments]    ${button}    ${expected_name}
    ${promise}=    Promise To Wait For Download    ${OUTPUT_DIR}/downloads/${expected_name}
    Click    ${button}
    ${file}=    Wait For    ${promise}
    Should Be Equal    ${file}[suggestedFilename]    ${expected_name}
    ${size}=    Get File Size    ${file}[saveAs]
    Should Be True    ${size} > 50000    ${expected_name} is only ${size} bytes
    ${head}=    Evaluate    open(r'''${file}[saveAs]''', 'rb').read(5)
    Should Be Equal    ${head}    ${{b'%PDF-'}}    ${expected_name} is not a PDF

Current Theme Should Be
    [Arguments]    ${theme}
    Get Attribute    html    data-theme    ==    ${theme}

Section Should Be In View
    [Documentation]    After clicking a menu link, the section's heading must be on screen.
    [Arguments]    ${section_id}
    ${top}=    Get BoundingBox    css=#${section_id}    y
    ${height}=    Evaluate JavaScript    ${None}    () => window.innerHeight
    Should Be True    -5 <= ${top} < ${height}    \#${section_id} is not on screen (top=${top})

Page Should Not Scroll Sideways
    ${overflow}=    Evaluate JavaScript    ${None}
    ...    () => document.documentElement.scrollWidth - window.innerWidth
    Should Be True    ${overflow} <= 0    Page is ${overflow}px wider than the screen

Get All External Links
    ${links}=    Evaluate JavaScript    ${None}
    ...    () => [...document.querySelectorAll('a[href^="http"]')].map(a => a.href)
    RETURN    ${links}

Get All Page Assets
    [Documentation]    Same-site files the page depends on: images, PDFs and the link-preview image.
    ${assets}=    Evaluate JavaScript    ${None}
    ...    () => [...new Set([
    ...        ...[...document.images].map(i => i.src),
    ...        ...[...document.querySelectorAll('a[href$=".pdf"]')].map(a => a.href),
    ...        location.origin + new URL(document.querySelector('meta[property="og:image"]').content).pathname,
    ...    ])].filter(u => u.startsWith(location.origin))
    RETURN    ${assets}
