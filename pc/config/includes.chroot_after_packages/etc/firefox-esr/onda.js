// Sin la pestaña de avisos en ingles ni la bienvenida la primera vez
pref("datareporting.policy.firstRunURL", "");
pref("toolkit.telemetry.reportingpolicy.firstRun", false);
pref("browser.aboutwelcome.enabled", false);
pref("browser.shell.checkDefaultBrowser", false);
// No manda datos de uso a Mozilla; por eso tampoco hace falta el aviso
pref("datareporting.healthreport.uploadEnabled", false);
pref("datareporting.policy.dataSubmissionPolicyBypassNotification", true);
