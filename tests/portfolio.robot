*** Settings ***
Documentation       End-to-end checks for https://ashishanshoo.github.io.
...                 GitHub Actions runs them on every push and once a day against a local copy of the
...                 commit (the site only deploys if they pass), then re-runs every non-external test against
...                 the live site once it serves the new build. Tags: smoke = core checks, external = depends on
...                 other websites (cannot block a deploy on push; fails the daily run).
Resource            resources/portfolio.resource
Suite Setup         Start Browser
Test Setup          Open Portfolio


*** Test Cases ***
Home Page Shows Name, Role And Photo
    [Tags]    smoke
    Get Title    contains    ${NAME}
    Get Text    css=header.hero .role    contains    SDET
    Get Text    css=header.hero .pill    contains    Available from
    Get Element States    ${HERO_PHOTO}    contains    visible
    ${loaded}=    Evaluate JavaScript    ${HERO_PHOTO}    (img) => img.complete && img.naturalWidth > 0
    Should Be True    ${loaded}    Profile photo did not load

General CV Downloads As A Real PDF
    [Tags]    smoke    cv
    Download Should Be A Real PDF    ${CV_BUTTON}    Ashish_Sharma_CV.pdf

Web3 CV Downloads As A Real PDF
    [Tags]    cv
    Download Should Be A Real PDF    ${WEB3_CV_BUTTON}    Ashish_Sharma_CV_Web3.pdf

Contact Buttons Point To The Right Person
    [Documentation]    Email, call, WhatsApp and LinkedIn must all reach Ashish, in the hero and in Contact.
    [Tags]    smoke    contact
    Get Attribute    ${EMAIL_BUTTON}    href    ==    mailto:${EMAIL}
    Get Attribute    ${CALL_BUTTON}    href    ==    tel:+${PHONE_DIGITS}
    Get Attribute    ${WHATSAPP_BUTTON}    href    ==    https://wa.me/${PHONE_DIGITS}
    Get Attribute    ${LINKEDIN_BUTTON}    href    ==    ${LINKEDIN_URL}
    Get Element Count    css=#contact a[href="tel:+${PHONE_DIGITS}"]    ==    1
    Get Element Count    css=#contact a[href="https://wa.me/${PHONE_DIGITS}"]    ==    1
    Get Element Count    css=#contact a[href="mailto:${EMAIL}"]    ==    1
    Get Element Count    css=#contact a[href="${LINKEDIN_URL}"]    ==    1

Call Button Reveals The Number On Hover
    [Tags]    contact
    Get Element States    ${CALL_NUMBER}    contains    hidden
    Hover    ${CALL_BUTTON}
    Get Element States    ${CALL_NUMBER}    contains    visible
    Get Text    ${CALL_NUMBER}    ==    +91 98158 87272

Theme Toggle Switches And Remembers The Choice
    [Tags]    ui
    Emulate Media    colorScheme=light
    Click    ${THEME_TOGGLE}
    Current Theme Should Be    dark
    Reload
    Current Theme Should Be    dark
    Click    ${THEME_TOGGLE}
    Current Theme Should Be    light

Menu Links Scroll To Their Sections
    [Tags]    ui
    FOR    ${section}    IN    work    code    experience    skills    contact
        Click    css=nav a[href="#${section}"]
        Wait For Condition    Url    should end with    \#${section}
        Wait For Scrolling To Stop
        Section Should Be In View    ${section}
    END

Every Image Loads And Has A Description
    [Documentation]    Broken images look bad; images without alt text are an accessibility failure.
    ...                Loading is checked for the site's own images; other sites' images (the GitHub
    ...                status badge) are covered by the alt-text check only, so GitHub can't block a deploy.
    [Tags]    a11y
    ${problems}=    Evaluate JavaScript    ${None}
    ...    async () => {
    ...        const imgs = [...document.images];
    ...        imgs.forEach(i => { i.loading = 'eager'; });
    ...        await Promise.all(imgs.map(i => i.complete ? null : new Promise(r => { i.onload = i.onerror = r; })));
    ...        const own = i => new URL(i.src).origin === location.origin;
    ...        return [
    ...            ...imgs.filter(i => own(i) && !i.naturalWidth).map(i => 'did not load: ' + i.src),
    ...            ...imgs.filter(i => !i.alt.trim()).map(i => 'no alt text: ' + i.src),
    ...        ];
    ...    }
    Should Be Empty    ${problems}    Image problems: ${problems}

Site Files Are All Reachable
    [Documentation]    Images, both CVs and the link-preview thumbnail must exist on the site itself.
    [Tags]    links
    ${assets}=    Get All Page Assets
    All Links Should Be Reachable    ${assets}

External Links Are Not Broken
    [Documentation]    GitHub repos, WhatsApp, LinkedIn: catches links that die after publishing.
    [Tags]    links    external
    ${links}=    Get All External Links
    Should Not Be Empty    ${links}
    All Links Should Be Reachable    ${links}

Link Preview Is Set Up For LinkedIn And WhatsApp
    [Tags]    seo
    Get Attribute    meta[property="og:title"]    content    contains    ${NAME}
    Get Attribute    meta[property="og:description"]    content    validate    len(value) > 40
    Get Attribute    meta[property="og:image"]    content    matches    ^https://ashishanshoo\\.github\\.io/.+\\.png$
    Get Attribute    meta[name="description"]    content    validate    len(value) > 80

Phone Layout Has No Sideways Scroll And Photo Sits Above Name
    [Tags]    mobile
    [Setup]    Open Portfolio    ${PHONE}
    Page Should Not Scroll Sideways
    ${photo_y}=    Get BoundingBox    ${HERO_PHOTO}    y
    ${name_y}=    Get BoundingBox    ${HERO_NAME}    y
    Should Be True    ${photo_y} < ${name_y}    On phones the photo should sit above the name
    Get Element States    ${CALL_BUTTON}    contains    visible
    Get Element States    ${WHATSAPP_BUTTON}    contains    visible

Page Has No JavaScript Errors
    [Tags]    smoke
    Reload
    ${errors}=    Evaluate JavaScript    ${None}
    ...    () => performance.getEntriesByType('resource').filter(r => r.responseStatus >= 400).map(r => r.name)
    Should Be Empty    ${errors}    Files failed to load: ${errors}
    ${crashes}=    Get Page Errors
    Should Be Empty    ${crashes}    Uncaught JavaScript errors: ${crashes}
    ${logs}=    Get Console Log
    ${js_errors}=    Evaluate    [m for m in $logs if m.get('type') == 'error']
    Should Be Empty    ${js_errors}    Console errors: ${js_errors}
