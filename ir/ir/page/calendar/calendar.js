// frappe.pages['calendar'].on_page_load = function(wrapper) {

//     let page = frappe.ui.make_app_page({
//         parent: wrapper,
//         title: 'Attendance Calendar',
//         single_column: true
//     });

//     console.log("Page Loaded");

//     let $calendar = $('<div id="calendar-view"></div>').appendTo(page.body);

//     // ✅ Load FullCalendar properly
//     frappe.require([
//         "https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.js",
//         "https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.css"
//     ], () => {

//         console.log("FullCalendar Loaded");

//         let calendar = new FullCalendar.Calendar($calendar[0], {
//             initialView: 'dayGridMonth',

//             headerToolbar: {
//                 left: 'prev,next today',
//                 center: 'title',
//                 right: 'dayGridMonth,timeGridWeek'
//             },

//             events: function(fetchInfo, successCallback) {
//                 frappe.call({
//                     method: "ir.ir.page.calendar.calendar.get_attendance_events",
//                     args: {
//                         start: fetchInfo.startStr,
//                         end: fetchInfo.endStr
//                     },
//                     callback: function(r) {
//                         successCallback(r.message || []);
//                     }
//                 });
//             }
//         });

//         calendar.render();
//     });
// };

frappe.pages['calendar'].on_page_load = function(wrapper) {

    let page = frappe.ui.make_app_page({
        parent: wrapper,
        title: 'Attendance Calendar',
        single_column: true
    });

    let $calendar = $('<div id="calendar-view"></div>').appendTo(page.body);

    frappe.require([
        "https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.js",
        "https://cdn.jsdelivr.net/npm/fullcalendar@5.11.3/main.min.css"
    ], () => {
            $("<style>")
                .prop("type", "text/css")
                .html(`
                    .fc-event, .fc-daygrid-event {
                        border: none !important;
                    }
                `)
                .appendTo("head");
            $("<style>")
            .prop("type", "text/css")
            .html(`
                .fc-daygrid-event {
                    padding: 6px 8px !important;
                    font-size: 13px !important;
                    font-weight: 600;
                    border-radius: 6px;
                }

                .fc-daygrid-event .fc-event-title {
                    font-size: 13px;
                }
            `)
            .appendTo("head");
                
        let calendar = new FullCalendar.Calendar($calendar[0], {

            initialView: 'dayGridMonth',

            headerToolbar: {
                left: 'prev,next today',
                center: 'title',
                right: 'dayGridMonth,timeGridWeek'
            },

            // ✅ FETCH EVENTS
            events: function(fetchInfo, successCallback) {
                frappe.call({
                    method: "ir.ir.page.calendar.calendar.get_attendance_events",
                    args: {
                        start: fetchInfo.startStr,
                        end: fetchInfo.endStr
                    },
                    callback: function(r) {
                        successCallback(r.message || []);
                    }
                });
            },

            // ✅ STYLE EVENTS (IMPORTANT)
            eventDidMount: function(info) {

                // Gradient support (FullCalendar doesn't support directly)
                if (info.event.backgroundColor &&
                    info.event.backgroundColor.includes("linear-gradient")) {

                    info.el.style.background = info.event.backgroundColor;
                    info.el.style.border = "none";
                }
            },

            // ✅ CLICK EVENT (OPEN ATTENDANCE DOC)
            eventClick: function(info) {
                if (info.event.id) {
                    frappe.set_route("Form", "Attendance", info.event.id);
                }
            },

            // ✅ TOOLTIP (SHOW FULL INFO)
            eventMouseEnter: function(info) {
                let title = info.event.title;
                $(info.el).attr("title", "Status: " + title);
            }

        });

        calendar.render();
    });
};