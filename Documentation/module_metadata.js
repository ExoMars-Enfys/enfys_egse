const MODULE_METADATA = {
  "root": "main.py",
  "generated_from": "src/**/*.py",
  "module_count": 95,
  "modules": [
    {
      "path": "src/desktop_app.py",
      "package": "desktop_app.py",
      "module": "desktop_app",
      "description": "Desktop application wrapper using pywebview.\nRuns the NiceGUI app as a standalone desktop application.",
      "functions": [
        {
          "name": "run_app_in_desktop",
          "line": 24,
          "description": "Run the NiceGUI app in a pywebview desktop window.\n\nArgs:\n    default_mode: Starting mode (EB or OB)\n    psu_port: PSU serial port object\n    psu_lock: Lock for PSU access\n    ob_port: OB serial port object\n    port_lock: Lock for port access\n    stop_event: Event to signal shutdown\n    psu_mode_state: PSU mode state dict\n    reload: Enable hot reload (for development)",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/egse_dump_decoder.py",
      "package": "egse_dump_decoder.py",
      "module": "egse_dump_decoder",
      "description": "Provides `egse_dump_decoder` module logic.",
      "functions": [],
      "classes": [
        {
          "name": "EGSEDumpDecoder",
          "line": 12,
          "description": "This class implements an iterator which can be used to decode an EGSE log\ncontaining timestamps and hex data.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 48,
              "description": "Initialise the iterator.\n\nArguments:\nlog_file_name -- The name of the EGSE log file to read.",
              "kind": "method"
            },
            {
              "name": "__iter__",
              "line": 61,
              "description": "The iterator.\n\nThis function reads the file, a line at a time and validates the\nCRC. If this are OK, the hex data is decoded using the parser in tm.py\nand the date and resulting TM object are yielded.\n\nUsage would be something like:\n\n   log_reader = EGSEDumpDecoder(\"something_SCI.LOG\")\n   for timestamp, entry in log_reader:\n       # Do something with timestamp and entry",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/main.py",
      "package": "main.py",
      "module": "main",
      "description": "Provides `main` module logic.",
      "functions": [
        {
          "name": "init_arparse",
          "line": 35,
          "description": "",
          "kind": "function"
        },
        {
          "name": "setup_logs",
          "line": 56,
          "description": "",
          "kind": "function"
        },
        {
          "name": "clean_exit",
          "line": 83,
          "description": "Gracefully winds down background telemetry tasks and returns PSU to Local mode.",
          "kind": "function"
        },
        {
          "name": "main",
          "line": 134,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tek_scope_api.py",
      "package": "tek_scope_api.py",
      "module": "tek_scope_api",
      "description": "Provides `tek_scope_api` module logic.",
      "functions": [
        {
          "name": "find_scope",
          "line": 343,
          "description": "Discover Tektronix VISA instruments visible to the PyVISA-py backend.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "ScopeConnectionError",
          "line": 16,
          "description": "Raised when a VISA scope cannot be connected or controlled.",
          "bases": [
            "RuntimeError"
          ],
          "methods": []
        },
        {
          "name": "TekScope",
          "line": 20,
          "description": "Small PyVISA interface for Tektronix MSO 4 Series single-shot captures.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 25,
              "description": "",
              "kind": "method"
            },
            {
              "name": "connect",
              "line": 35,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_read_idn",
              "line": 59,
              "description": "Read the scope identity once after clearing any stale VISA reply.",
              "kind": "method"
            },
            {
              "name": "__enter__",
              "line": 63,
              "description": "",
              "kind": "method"
            },
            {
              "name": "__exit__",
              "line": 66,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 69,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_require_connection",
              "line": 86,
              "description": "",
              "kind": "method"
            },
            {
              "name": "write",
              "line": 91,
              "description": "",
              "kind": "method"
            },
            {
              "name": "query",
              "line": 97,
              "description": "",
              "kind": "method"
            },
            {
              "name": "idn",
              "line": 103,
              "description": "",
              "kind": "method"
            },
            {
              "name": "recall_setup",
              "line": 106,
              "description": "Recall a local Tek setup archive or a setup file stored on the scope.",
              "kind": "method"
            },
            {
              "name": "configure_single_rising_trigger",
              "line": 146,
              "description": "Use the recalled current-probe source, whose configured units are amperes.",
              "kind": "method"
            },
            {
              "name": "configure_inrush_capture",
              "line": 176,
              "description": "Configure the Off-to-Safe in-rush view: CH1 at 2 A/div and rising trigger.",
              "kind": "method"
            },
            {
              "name": "configure_mode_transition_capture",
              "line": 199,
              "description": "Apply specified mode-transition axes, preserving any unspecified axis.",
              "kind": "method"
            },
            {
              "name": "set_trigger_level_current_ma",
              "line": 243,
              "description": "Set the edge-trigger level from mA, using the configured current-probe units.",
              "kind": "method"
            },
            {
              "name": "arm_single",
              "line": 266,
              "description": "Arm a single acquisition without waiting for its future trigger.",
              "kind": "method"
            },
            {
              "name": "wait_for_capture",
              "line": 273,
              "description": "Wait for a single sequence to trigger and stop.",
              "kind": "method"
            },
            {
              "name": "save_waveforms",
              "line": 288,
              "description": "Transfer enabled channel waveforms and scaling metadata to a CSV file.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/analysis_modules/acq_visual_replay.py",
      "package": "analysis_modules",
      "module": "acq_visual_replay",
      "description": "Interactive visual replay for SCI ACQ current checks.\n\nGenerates per-run Plotly HTML files that replay:\n- CURRENT_OPERATING_STATE over time\n- MTR_FLAGS.MOVING over time\n- PSU CH4 raw current and MA(5)\n- ACQ command time, t+150 s check time, and the 3 s check window\n- heater-aware expected current band and measured median used by the live check",
      "functions": [
        {
          "name": "_extract_acq_times",
          "line": 82,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_is_local_pair",
          "line": 110,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_pick_local_psu",
          "line": 122,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parse_rs422_hk",
          "line": 130,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_latest_hk_before",
          "line": 205,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_build_psu_series",
          "line": 215,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_median",
          "line": 242,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_homing_transition_times",
          "line": 253,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_collect_events_for_root",
          "line": 268,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_render_run_html",
          "line": 369,
          "description": "",
          "kind": "function"
        },
        {
          "name": "generate_replay_suite",
          "line": 662,
          "description": "",
          "kind": "function"
        },
        {
          "name": "main",
          "line": 761,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "HkPoint",
          "line": 43,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "CheckEvent",
          "line": 54,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "ReplayOptions",
          "line": 73,
          "description": "",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/analysis_modules/analysis.py",
      "package": "analysis_modules",
      "module": "analysis",
      "description": "Provides `analysis` module logic.",
      "functions": [
        {
          "name": "_decode_hk_flags_if_available",
          "line": 40,
          "description": "Apply optional decode helpers when exposed by eb_packet_utility.",
          "kind": "function"
        },
        {
          "name": "_eb_thermistor_to_temp",
          "line": 54,
          "description": "Convert EB thermistor ADU to degC with backward-compatible helper lookup.",
          "kind": "function"
        },
        {
          "name": "analysis",
          "line": 69,
          "description": "Analyze RS422 log file and create plots for EB and OB data.",
          "kind": "function"
        },
        {
          "name": "_read_all_packets",
          "line": 255,
          "description": "Read all packets from RS422 log file.",
          "kind": "function"
        },
        {
          "name": "_read_hk_line_log_packets",
          "line": 312,
          "description": "Read packets from line-based HK log format: '<timestamp> - <hex words>'.",
          "kind": "function"
        },
        {
          "name": "_parse_timestamp_text",
          "line": 365,
          "description": "Parse a timestamp string using known datetime formats.",
          "kind": "function"
        },
        {
          "name": "_apply_time_cutoff",
          "line": 375,
          "description": "Trim EB/OB/PSU data after a given time-of-day cutoff (HH:MM[:SS]).",
          "kind": "function"
        },
        {
          "name": "_build_error128_zoom_data",
          "line": 419,
          "description": "Build zoomed data from 5 samples before first Error 128 to the end.",
          "kind": "function"
        },
        {
          "name": "_extract_packet_timestamp",
          "line": 465,
          "description": "Extract packet timestamp from telemetry line context.",
          "kind": "function"
        },
        {
          "name": "_read_psu_log",
          "line": 499,
          "description": "Read PSU log file and extract CH3/CH4 voltage and current time series.",
          "kind": "function"
        },
        {
          "name": "_build_timeseries",
          "line": 580,
          "description": "Build time series data from packets.",
          "kind": "function"
        },
        {
          "name": "_get_state_name",
          "line": 683,
          "description": "Convert state code to human readable name.",
          "kind": "function"
        },
        {
          "name": "_get_state_color",
          "line": 694,
          "description": "Convert state code to color for plotting.",
          "kind": "function"
        },
        {
          "name": "_error_bits_to_value",
          "line": 705,
          "description": "Convert ERROR_FLAGS_BITS object to an integer for comparison.",
          "kind": "function"
        },
        {
          "name": "_decode_error_flags",
          "line": 724,
          "description": "Extract active EB error flags from decoded ERROR_FLAGS_BITS object.",
          "kind": "function"
        },
        {
          "name": "_format_error_description",
          "line": 742,
          "description": "Format EB error description for display.",
          "kind": "function"
        },
        {
          "name": "_show_error_popup",
          "line": 770,
          "description": "Display EB error information in a popup window.",
          "kind": "function"
        },
        {
          "name": "_format_hk_data",
          "line": 790,
          "description": "Format HK packet data for display.",
          "kind": "function"
        },
        {
          "name": "_get_hk_packet_from_pick",
          "line": 865,
          "description": "Resolve clicked sample to nearest HK packet in time.",
          "kind": "function"
        },
        {
          "name": "_show_hk_popup",
          "line": 901,
          "description": "Display HK data in a popup window.",
          "kind": "function"
        },
        {
          "name": "_create_eb_plot",
          "line": 919,
          "description": "Create EB window with voltage and temperature plots.",
          "kind": "function"
        },
        {
          "name": "_create_ob_plot",
          "line": 1063,
          "description": "Create OB window with voltage and temperature plots.",
          "kind": "function"
        },
        {
          "name": "_create_psu_plot",
          "line": 1200,
          "description": "Create PSU window with CH3/CH4 current plots.",
          "kind": "function"
        },
        {
          "name": "_create_ob_abs_steps_plot",
          "line": 1318,
          "description": "Create OB absolute motor steps plot over time.",
          "kind": "function"
        },
        {
          "name": "_build_arg_parser",
          "line": 1379,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_save_open_figures",
          "line": 1412,
          "description": "Save all currently open matplotlib figures (as displayed in the plotting window).",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/analysis_modules/plot_all.py",
      "package": "analysis_modules",
      "module": "plot_all",
      "description": "Combined analysis: HK temperatures, HK voltages, SWIR, and MWIR\non a single shared datetime x-axis.  Zooming any subplot updates all others.",
      "functions": [
        {
          "name": "_parse_rs422_timestamp",
          "line": 49,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parse_native_timestamp",
          "line": 68,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_native_log_line_bytes",
          "line": 77,
          "description": "Return ``(timestamp, payload_bytes)`` for native OB byte-log lines.",
          "kind": "function"
        },
        {
          "name": "_unpack_struct",
          "line": 94,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_decode_native_flag_byte",
          "line": 107,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_native_ob_adc12",
          "line": 119,
          "description": "Normalise native OB ADC values to a 12-bit ADU value.",
          "kind": "function"
        },
        {
          "name": "extract_ob_hk_packets",
          "line": 132,
          "description": "Read the application's native ``*_HK.LOG`` format.",
          "kind": "function"
        },
        {
          "name": "extract_ob_sci_packets",
          "line": 165,
          "description": "Read native ``*_SCI.LOG`` packets into plot_all's common SCI representation.",
          "kind": "function"
        },
        {
          "name": "discover_ob_log_sets",
          "line": 208,
          "description": "Discover matching native HK/SCI/PSU files from selected files or folders.\n\nSelecting any one of ``<prefix>_HK.LOG``, ``<prefix>_SCI.LOG`` or\n``<prefix>_PSU.log`` discovers the siblings with the same prefix.  Passing a\ndirectory discovers every session prefix beneath that directory.",
          "kind": "function"
        },
        {
          "name": "discover_rs422_logs",
          "line": 289,
          "description": "Expand selected folders into their RS422 logs, retaining directly selected files.",
          "kind": "function"
        },
        {
          "name": "_select_multiple_folders",
          "line": 317,
          "description": "Open the native Windows folder picker with multi-select enabled.",
          "kind": "function"
        },
        {
          "name": "merge_psu_arrays",
          "line": 466,
          "description": "Merge one or more PSU logs into one chronologically sorted plot structure.",
          "kind": "function"
        },
        {
          "name": "build_psu_arrays",
          "line": 492,
          "description": "Load PSU CH3/CH4 voltage and current samples for plotting.",
          "kind": "function"
        },
        {
          "name": "extract_hk_packets",
          "line": 520,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_extract_temperatures",
          "line": 569,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_extract_voltages",
          "line": 612,
          "description": "",
          "kind": "function"
        },
        {
          "name": "build_hk_arrays",
          "line": 644,
          "description": "",
          "kind": "function"
        },
        {
          "name": "build_sci_temperature_series",
          "line": 685,
          "description": "Convert available SCI header temperatures into timestamped plot series.",
          "kind": "function"
        },
        {
          "name": "build_hk_motor_anchors",
          "line": 707,
          "description": "Return time-ordered motor positions for one SCI source.",
          "kind": "function"
        },
        {
          "name": "interpolate_mode0_sci_times",
          "line": 727,
          "description": "Assign Mode 0 sample times by walking backward from each packet timestamp.",
          "kind": "function"
        },
        {
          "name": "list_numeric_hk_fields",
          "line": 780,
          "description": "Return sorted HK field names that contain at least one numeric value.",
          "kind": "function"
        },
        {
          "name": "build_hk_field_series",
          "line": 792,
          "description": "Build timestamp/value arrays for one HK field, coercing missing/non-numeric to NaN.",
          "kind": "function"
        },
        {
          "name": "list_numeric_sci_fields",
          "line": 820,
          "description": "Return numeric SCI parameters available for dynamic plotting.\n\nThe standard detector/motor sample fields are available for both RS422 and\nnative OB science.  Native OB logs additionally expose every numeric field\ndecoded from ``tmstruct.sci`` (offsets, status, temperatures, CRC, etc.).",
          "kind": "function"
        },
        {
          "name": "build_sci_field_series",
          "line": 846,
          "description": "Build timestamp/value arrays for one SCI parameter.\n\nSample-level detector channels and motor steps are flattened across packets\nand use the same reconstructed sample timestamps as the main SCI plots.\nOther native OB SCI fields are packet-level values plotted at packet receive\ntimestamps.",
          "kind": "function"
        },
        {
          "name": "_custom_field_key",
          "line": 894,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_split_custom_field_key",
          "line": 898,
          "description": "Return (source, field) while keeping legacy unprefixed HK keys valid.",
          "kind": "function"
        },
        {
          "name": "_custom_field_label",
          "line": 910,
          "description": "",
          "kind": "function"
        },
        {
          "name": "extract_acq_windows",
          "line": 922,
          "description": "Return list of (start_dt, end_dt) covering periods where CURRENT_OPERATING_STATE == 0x08.\n\nConsecutive ACQUISITION HK packets separated by <= gap_tolerance_s are merged\ninto a single window (accounts for the 10-s HK rate used during acquisition).",
          "kind": "function"
        },
        {
          "name": "filter_sci_to_acq_windows",
          "line": 950,
          "description": "NaN-mask sci channel arrays for points that fall outside acquisition windows.\n\nA margin_s buffer is added around each window to account for HK reporting\nlatency and the sci packet arriving slightly after acquisition ends.\nReturns masked copies of all six channel lists.",
          "kind": "function"
        },
        {
          "name": "extract_acq_configs_tcs",
          "line": 984,
          "description": "Parse all set_acq_configs TCs from the RS422 log.\n\nReturns a list of dicts (sorted by timestamp):\n    {\"timestamp\": datetime, \"mode\": int, \"sample_time_raw\": int,\n     \"duration_raw\": int, \"spacing_ms\": float}",
          "kind": "function"
        },
        {
          "name": "_find_preceding_acq_config",
          "line": 1045,
          "description": "Return the most recent set_acq_configs TC that precedes *sci_timestamp*, or None.",
          "kind": "function"
        },
        {
          "name": "_decode_sci_packet",
          "line": 1058,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_extract_sci_series",
          "line": 1073,
          "description": "",
          "kind": "function"
        },
        {
          "name": "extract_sci_packets",
          "line": 1108,
          "description": "",
          "kind": "function"
        },
        {
          "name": "build_sci_arrays",
          "line": 1165,
          "description": "Build combined sci arrays using real datetime objects for the x-axis.\n\nIf *acq_configs_list* is provided, the sample spacing for each packet is\nderived from the most recent preceding set_acq_configs TC:\n  - Mode 1 (fixed-point): spacing = sample_time_raw * 10 ms\n  - Mode 0 (spectrum) or no TC found: derive from adjacent packet timestamps\n    or fall back to 260 ms.",
          "kind": "function"
        },
        {
          "name": "detect_error_states",
          "line": 1582,
          "description": "Detect transitions in EB error flags, OB errors, and motor errors.\n\nReturns a list of (timestamp, eb_flags, ob_errors, mtr_errors) tuples,\none entry per state change.  Each *_flags/*_errors is a sorted list of\nflag names whose value is 1.  An entry with all-empty lists means all\nerrors cleared.",
          "kind": "function"
        },
        {
          "name": "_print_error_states_section",
          "line": 1625,
          "description": "",
          "kind": "function"
        },
        {
          "name": "detect_hk_anomalies",
          "line": 1650,
          "description": "Detect gaps > gap_threshold s and per-channel value jumps at each threshold.\n\nReturns:\n    gaps             \u2013 list of (t_start, t_end, dt_seconds)\n    temp_jumps       \u2013 {frac: {channel: [(timestamp, value, delta), ...]}}\n    volt_jumps       \u2013 {frac: {channel: [(timestamp, value, delta), ...]}}",
          "kind": "function"
        },
        {
          "name": "_fmt_pct",
          "line": 1698,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_print_jump_section",
          "line": 1702,
          "description": "",
          "kind": "function"
        },
        {
          "name": "print_anomaly_summary",
          "line": 1721,
          "description": "",
          "kind": "function"
        },
        {
          "name": "build_error_byte_arrays",
          "line": 1741,
          "description": "Build raw error/warning byte/flag arrays from HK packets.",
          "kind": "function"
        },
        {
          "name": "_draw_all_axes",
          "line": 1831,
          "description": "Clear and redraw all subplots in-place.",
          "kind": "function"
        },
        {
          "name": "main",
          "line": 2335,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "ClickHandler",
          "line": 1305,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 1306,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_format_x_value",
              "line": 1346,
              "description": "Return an exact, readable x value for numeric and datetime axes.",
              "kind": "method"
            },
            {
              "name": "_show_nearest_datapoint",
              "line": 1368,
              "description": "Annotate the nearest actual plotted sample in the clicked axes.",
              "kind": "method"
            },
            {
              "name": "_show_error_popup",
              "line": 1457,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_try_error_popup",
              "line": 1478,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_handle_datapoint_click",
              "line": 1494,
              "description": "",
              "kind": "method"
            },
            {
              "name": "on_click",
              "line": 1560,
              "description": "",
              "kind": "method"
            },
            {
              "name": "on_pick",
              "line": 1564,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/analysis_modules/rs422_excel_extractor.py",
      "package": "analysis_modules",
      "module": "rs422_excel_extractor",
      "description": "Recursively summarise a thermal-test folder into a new Excel workbook.\n\nThis script deliberately reuses ``utility_modules.eb_packet_utility`` from the\nEnfys analysis project, so packet decoding and engineering-unit conversions stay\nconsistent with analysis.py / plot_all.py.  A single selected folder supplies\nRS422, PSU, MSC1, MSC2, and TP1000/TRP logs; the workbook is created beside them.",
      "functions": [
        {
          "name": "finite",
          "line": 170,
          "description": "",
          "kind": "function"
        },
        {
          "name": "choose",
          "line": 178,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_tec_at_setpoint",
          "line": 191,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_tec_at_setpoint_row",
          "line": 195,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_operating_state",
          "line": 204,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_flag",
          "line": 209,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_tec_current_a",
          "line": 214,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_heaters_commanded",
          "line": 219,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_boards_enabled",
          "line": 228,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_motor_moving",
          "line": 234,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk_heater_config_matches",
          "line": 238,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_acquisition_intervals",
          "line": 253,
          "description": "Return acquisition start/end and the t+150 s state-current check point.",
          "kind": "function"
        },
        {
          "name": "detect_state_condition_times",
          "line": 293,
          "description": "Reconstruct FFT state-check points directly from decoded HK conditions.",
          "kind": "function"
        },
        {
          "name": "parse_filename_time",
          "line": 397,
          "description": "",
          "kind": "function"
        },
        {
          "name": "parse_bound",
          "line": 407,
          "description": "",
          "kind": "function"
        },
        {
          "name": "discover_logs",
          "line": 421,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_sft_directory",
          "line": 435,
          "description": "Return the nearest ancestor named for an SFT run.",
          "kind": "function"
        },
        {
          "name": "_run_name_for_log",
          "line": 443,
          "description": "",
          "kind": "function"
        },
        {
          "name": "group_logs_by_sft",
          "line": 448,
          "description": "Keep every RS422 fragment from one SFT on a single decoded timeline.",
          "kind": "function"
        },
        {
          "name": "parse_context_timestamp",
          "line": 477,
          "description": "",
          "kind": "function"
        },
        {
          "name": "payloads_from_log",
          "line": 502,
          "description": "",
          "kind": "function"
        },
        {
          "name": "import_decoder",
          "line": 544,
          "description": "",
          "kind": "function"
        },
        {
          "name": "convert_hk",
          "line": 563,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_iter_numeric_fields",
          "line": 634,
          "description": "",
          "kind": "function"
        },
        {
          "name": "science_raw_temperatures",
          "line": 681,
          "description": "",
          "kind": "function"
        },
        {
          "name": "science_temperatures_from_payload",
          "line": 699,
          "description": "Read the six >u16 eb_sci temperatures directly from fixed byte offsets.",
          "kind": "function"
        },
        {
          "name": "summarise",
          "line": 719,
          "description": "Summarise one complete SFT, which may span several RS422 log files.",
          "kind": "function"
        },
        {
          "name": "_parse_msc_csv",
          "line": 837,
          "description": "Read an MSC CSV using a zero-based temperature column index.",
          "kind": "function"
        },
        {
          "name": "_tp1000_date",
          "line": 861,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parse_tp1000",
          "line": 874,
          "description": "Read TP1000 text or CSV rows.",
          "kind": "function"
        },
        {
          "name": "_spreadsheet_date",
          "line": 910,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_spreadsheet_time",
          "line": 928,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_spreadsheet_timestamp",
          "line": 960,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_date_from_sheet_name",
          "line": 974,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_workbook_table_dates",
          "line": 987,
          "description": "Map (worksheet name, table header row) to dates embedded in table names.",
          "kind": "function"
        },
        {
          "name": "_parse_temperature_workbook",
          "line": 1041,
          "description": "Read full EB/OB logger workbooks and embedded TP1000 worksheets.",
          "kind": "function"
        },
        {
          "name": "discover_temperature_metadata",
          "line": 1129,
          "description": "Discover CSV/TXT and full XLSX EB, OB, and ROV temperature logs.",
          "kind": "function"
        },
        {
          "name": "_metadata_value_for_run",
          "line": 1194,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_derive_chamber_setpoint",
          "line": 1227,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_setpoint_from_run_name",
          "line": 1237,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_last_temperature_before",
          "line": 1251,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_rov_temperature_and_dwell_before",
          "line": 1266,
          "description": "",
          "kind": "function"
        },
        {
          "name": "metadata_for",
          "line": 1303,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_local_psu_logs",
          "line": 1342,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_read_psu_channel_samples",
          "line": 1361,
          "description": "",
          "kind": "function"
        },
        {
          "name": "find_channel_turn_on",
          "line": 1409,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_state_current_from_samples",
          "line": 1454,
          "description": "Return CH4/EB PSU current in mA over the post-condition check window.",
          "kind": "function"
        },
        {
          "name": "_state_current_at_condition",
          "line": 1473,
          "description": "",
          "kind": "function"
        },
        {
          "name": "offline_state_current_metadata",
          "line": 1491,
          "description": "Perform state-current extraction from detected HK conditions plus PSU logs.",
          "kind": "function"
        },
        {
          "name": "_sft_number",
          "line": 1514,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_row_datetime",
          "line": 1531,
          "description": "",
          "kind": "function"
        },
        {
          "name": "group_rows_by_test_matrix",
          "line": 1537,
          "description": "Select the preferred SFT per matrix cell but retain any valid non-matrix SFTs.",
          "kind": "function"
        },
        {
          "name": "write_workbook",
          "line": 1612,
          "description": "Create a standalone, formatted Summary workbook from the coded headers.",
          "kind": "function"
        },
        {
          "name": "select_inputs",
          "line": 1723,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_progress_update",
          "line": 1810,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_show_warning",
          "line": 1819,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_show_error",
          "line": 1826,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_show_info",
          "line": 1833,
          "description": "",
          "kind": "function"
        },
        {
          "name": "parse_cli_args",
          "line": 1840,
          "description": "",
          "kind": "function"
        },
        {
          "name": "main",
          "line": 1849,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "Packet",
          "line": 146,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "Summary",
          "line": 152,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "TemperaturePoint",
          "line": 164,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "ProgressDialog",
          "line": 1751,
          "description": "Small determinate progress window for the synchronous extraction flow.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 1754,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set",
              "line": 1794,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 1803,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/analysis_modules/sci_plot.py",
      "package": "analysis_modules",
      "module": "sci_plot",
      "description": "Provides `sci_plot` module logic.",
      "functions": [
        {
          "name": "_parse_sci_log_line",
          "line": 32,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_remove_offset_calibration",
          "line": 53,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parse_rs422_science",
          "line": 70,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_decode_rs422_sci_packet",
          "line": 141,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_extract_packet_series",
          "line": 156,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_plot_single_rs422_packet",
          "line": 192,
          "description": "",
          "kind": "function"
        },
        {
          "name": "plot_sci_log_file",
          "line": 255,
          "description": "",
          "kind": "function"
        },
        {
          "name": "plot_sci_from_rs422",
          "line": 350,
          "description": "",
          "kind": "function"
        },
        {
          "name": "plot_sci_packets",
          "line": 426,
          "description": "",
          "kind": "function"
        },
        {
          "name": "render_sci_packets_data_urls",
          "line": 496,
          "description": "",
          "kind": "function"
        },
        {
          "name": "render_sci_packets_interactive_html",
          "line": 613,
          "description": "Render SWIR/MWIR science plots as interactive Plotly HTML snippets.",
          "kind": "function"
        },
        {
          "name": "_collect_sci_offsets",
          "line": 736,
          "description": "Record the SWIR/MWIR DAC offset a SCI point/packet was captured with.",
          "kind": "function"
        },
        {
          "name": "_offset_title_suffix",
          "line": 746,
          "description": "Format the DAC offset(s) a measurement was taken with, for a plot title.",
          "kind": "function"
        },
        {
          "name": "render_sci_packets_plotly_figures",
          "line": 755,
          "description": "Render SWIR/MWIR science plots as Plotly Figure objects for NiceGUI ui.plotly.",
          "kind": "function"
        },
        {
          "name": "plot_sci_logs",
          "line": 865,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/core_modules/cmd_ids.py",
      "package": "core_modules",
      "module": "cmd_ids",
      "description": "Provides `cmd_ids` module logic.",
      "functions": [],
      "classes": []
    },
    {
      "path": "src/core_modules/eb_config.py",
      "package": "core_modules",
      "module": "eb_config",
      "description": "EB test configuration.",
      "functions": [],
      "classes": []
    },
    {
      "path": "src/core_modules/egse_config.py",
      "package": "core_modules",
      "module": "egse_config",
      "description": "Provides `egse_config` module logic.",
      "functions": [
        {
          "name": "_model_bitmap_value",
          "line": 131,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_expected_model_id",
          "line": 143,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/core_modules/ob_config.py",
      "package": "core_modules",
      "module": "ob_config",
      "description": "Measurement limits used by automated OB FFT verification.\n\nKeep qualification thresholds here rather than in other configuration modules so they can\nbe updated without changing protocol/application constants.",
      "functions": [],
      "classes": []
    },
    {
      "path": "src/core_modules/tmstruct.py",
      "package": "core_modules",
      "module": "tmstruct",
      "description": "Provides `tmstruct` module logic.",
      "functions": [],
      "classes": []
    },
    {
      "path": "src/scripts_modules/abu_sequences.py",
      "package": "scripts_modules",
      "module": "abu_sequences",
      "description": "Sequences for use by ABU.",
      "functions": [
        {
          "name": "hk_request",
          "line": 40,
          "description": "A thin wrapper around tc.hk_request.",
          "kind": "function"
        },
        {
          "name": "sci_request",
          "line": 45,
          "description": "A thin wrapper around tc.sci_request.\n\nThis specifies default values for sci_adc_samp and sci_adc_skip",
          "kind": "function"
        },
        {
          "name": "check_sci",
          "line": 53,
          "description": "A thin wrapper around sequences.check_sci.\n\nAgain, this specifies default values for sci_adc_samp and sci_adc_skip",
          "kind": "function"
        },
        {
          "name": "read_hk",
          "line": 61,
          "description": "A thin wrapper around sequences.parse_hk.\n\nI'm not sure why we've ended up with this duplication in abu_sequences,\nso I'm going to replace the body with a call out to sequences.parse_hk.",
          "kind": "function"
        },
        {
          "name": "power_on_mech",
          "line": 73,
          "description": "Check mechanism is powered. If not enable and set motor parameters.",
          "kind": "function"
        },
        {
          "name": "wait_movement_complete",
          "line": 84,
          "description": "Wait until a movement operation has completed.\n\nUses the optional num_steps_expected field to optimise polling for fast response.",
          "kind": "function"
        },
        {
          "name": "mv_pos_steps",
          "line": 108,
          "description": "Move the mechanism a certain number of steps positive (towards the base).\n\nAutomatically checks that we are not already at the base.",
          "kind": "function"
        },
        {
          "name": "mv_neg_steps",
          "line": 129,
          "description": "Move the mechanism a certain number of steps negative (towards the outer).\n\nAutomatically checks that we are not already at the outer.",
          "kind": "function"
        },
        {
          "name": "mv_abs_pos",
          "line": 149,
          "description": "Move to an absolute position.\n\nGet the current motor position, then send a relative command to\ntake it to the specified position.\n\n:param port: The serial port for comms with the instrument.\n:param position: The absolute motor position to move to.",
          "kind": "function"
        },
        {
          "name": "choose_dac_offsets",
          "line": 176,
          "description": "Select SWIR and MWIR DAC offsets using the default locations and targets.",
          "kind": "function"
        },
        {
          "name": "do_table_scan",
          "line": 189,
          "description": "Take science measurements across a MeasurementTable object.",
          "kind": "function"
        },
        {
          "name": "set_motor_parameters",
          "line": 240,
          "description": "Set default motor parameters and confirm values.",
          "kind": "function"
        },
        {
          "name": "set_offset_and_check_sci",
          "line": 260,
          "description": "Apply DAC offsets and check that they're now reported by HK and SCI.\n\nFunction that will power the detector board if it isn't already.\nApply the offsets, set within the variables.\nAutomatically request a science packet and ensure that the packet contents matches those set.",
          "kind": "function"
        },
        {
          "name": "home_to_base",
          "line": 295,
          "description": "Home to base with optional calibration.\n\nThis function powers the Mechanism board (if it isn't already).\nThen commands the motor to HOME to BASE, possibly with calibration.\nAs it moves it will report the relative and absolute steps.\nAfter movement is complete, it checks the general state is as expected.",
          "kind": "function"
        },
        {
          "name": "cal_motor_to_base",
          "line": 347,
          "description": "This is now a thin wrapper around home_to_base.",
          "kind": "function"
        },
        {
          "name": "home_to_outer",
          "line": 352,
          "description": "Home to outer, with optional calibration.\n\nThis function powers the Mechanism board (if it isn't already).\nThen commands the motor to HOME to OUTER, possibly with calibration.\nAs it moves it will report the relative and absolute steps.\nAfter movement is complete, it checks the general state is as expected.",
          "kind": "function"
        },
        {
          "name": "cal_motor_to_outer",
          "line": 404,
          "description": "This is now a thin wrapper around home_to_outer.",
          "kind": "function"
        },
        {
          "name": "move_and_measure",
          "line": 409,
          "description": "Move the specified number of steps forward or backward and then takes a measurement.\n\n0 steps can be entered and the sequence will just measure the same point once again.\n\nThis sequence should be executed once the motor has been HOMING and the offsets applied.\n\nThe motor moves from the Outer to Base using (positive steps)",
          "kind": "function"
        },
        {
          "name": "measurement_scan",
          "line": 445,
          "description": "Performs a very basic Enfys science measurement.\n\nHomes and Calibrates to Base\nGoes to the Outer\nDrives across the whole range of the mechanism using the step_spacing specified in the function\nHalts once Base Stop is reached",
          "kind": "function"
        },
        {
          "name": "measurement_scan_loop",
          "line": 474,
          "description": "Run 20 measurement scans.",
          "kind": "function"
        },
        {
          "name": "measurement_scan_neg",
          "line": 481,
          "description": "Performs a very basic Enfys science measurement, in reverse direction.",
          "kind": "function"
        },
        {
          "name": "sweep_offset_mwir",
          "line": 501,
          "description": "Sweep through MWIR DAC offset over the specified range of values.\n\nA science reading is the acquired at each DAC offset.",
          "kind": "function"
        },
        {
          "name": "sweep_offset_swir",
          "line": 511,
          "description": "Sweep through SWIR DAC offset over the specified range of values.\n\nA science reading is the acquired at each DAC offset.",
          "kind": "function"
        },
        {
          "name": "first_power_on_cal_base",
          "line": 521,
          "description": "Power on sequence with calibration to base.\n\nVery simple sequence that powers on both sub-systems.\nThen Calibrates the mech to BASE",
          "kind": "function"
        },
        {
          "name": "first_power_on_cal_outer",
          "line": 539,
          "description": "Power on sequence with calibration to outer.\n\nVery simple sequence that powers on both sub-systems.\nThen Calibrates the mech to OUTER.",
          "kind": "function"
        },
        {
          "name": "find_dac_offset",
          "line": 557,
          "description": "Perform binary chop on a DAC offset.\n\nThis function tries to find a DAC offset which results in a high gain output close\nto the value or target_output. The sensor that's *not* being configured has its gain\nvalue set to fixed_offset, while binary chop is used to find a suitable offset for\nthe sensor that *is* being configured.\n\nThe offset is returned, and the instrument is left configured with that offset.\n\n:param port: The serial port for comms with the instrument\n:param sensor_name: \"MWIR\" or \"SWIR\" - which sensor we're calibrating\n:param target_output: The output value we're aiming for\n:param fixed_offset: The fixed value that the other sensor will take during the chop.\n:param max_miss: If the final value is more than this distance from the target output, report a problem.\n:return: The DAC offset that gives an output closest to the target value.",
          "kind": "function"
        },
        {
          "name": "convert_logs",
          "line": 643,
          "description": "Generate CSV logs for convenience.\n\nConvert science and HK logs from hex to CSV, which will be placed in the\nsame directory as the original hex log files. The log files are flushed\nbefore reading.\n\nIf you add abu.convert_logs() as the last operation in the \"script\" area\nof main.py, this should mean you'll automatically get decoded logs as\nCSV files in the log directory.",
          "kind": "function"
        },
        {
          "name": "move_off_endstops",
          "line": 723,
          "description": "Make sure that the motor is at neither end stop.\n\n:param port: The serial port for comms with the instrument.",
          "kind": "function"
        },
        {
          "name": "measurement_table_scan",
          "line": 747,
          "description": "Perform the basic Enfys science measurement table operation.\n\nAfter an earlier Calibration to Outer and home to base!!!\nDoes ABC at SWIR and MWIR DAC locations.\nUses predefined table from measurement_table.py to generate a list of locations for taking readings.",
          "kind": "function"
        },
        {
          "name": "measurement_mode2",
          "line": 782,
          "description": "Perform the basic Enfys science measurement at a single position.\n\nAfter an earlier Calibration to Outer and home to base!!!\nDoes ABC at SWIR and MWIR DAC locations.\nScans first dark table.\nMoves to specified position.\nRepeatedly requests science packets, pausing interval_seconds between\nrequests, until total_duration_seconds have passed.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/EMC_HE.py",
      "package": "scripts_modules",
      "module": "EMC_HE",
      "description": "Provides `EMC_HE` module logic.",
      "functions": [
        {
          "name": "run_emc_he",
          "line": 15,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/EMC_HS.py",
      "package": "scripts_modules",
      "module": "EMC_HS",
      "description": "Provides `EMC_HS` module logic.",
      "functions": [
        {
          "name": "run_emc_hs",
          "line": 17,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/EMC_Init.py",
      "package": "scripts_modules",
      "module": "EMC_Init",
      "description": "Provides `EMC_Init` module logic.",
      "functions": [
        {
          "name": "run_emc_init",
          "line": 14,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/EMC_ReInit.py",
      "package": "scripts_modules",
      "module": "EMC_ReInit",
      "description": "Provides `EMC_ReInit` module logic.",
      "functions": [
        {
          "name": "run_emc_reinit",
          "line": 12,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/INADVERTENT_SWITCH_OFF.py",
      "package": "scripts_modules",
      "module": "INADVERTENT_SWITCH_OFF",
      "description": "Provides `INADVERTENT_SWITCH_OFF` module logic.",
      "functions": [
        {
          "name": "_report_check_result",
          "line": 25,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_state_check",
          "line": 34,
          "description": "Report readings and ask whether to continue if a required state check fails.",
          "kind": "function"
        },
        {
          "name": "_run_check",
          "line": 56,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_psu_off",
          "line": 70,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_boot_to_safe",
          "line": 149,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_enter_standby",
          "line": 165,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_tec_setpoint",
          "line": 181,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_motion_then_switch_off",
          "line": 198,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_fixed_point_then_switch_off",
          "line": 243,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_prepare_warm_boards_and_home",
          "line": 293,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_configure_flight_heaters",
          "line": 305,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_interrupt_during_acquisition",
          "line": 313,
          "description": "",
          "kind": "function"
        },
        {
          "name": "run_inadvertent_switch_off",
          "line": 333,
          "description": "Run the four inadvertent switch-off power-cycle tests.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/INST_20M_FIXED_POINT.py",
      "package": "scripts_modules",
      "module": "INST_20M_FIXED_POINT",
      "description": "Provides `INST_20M_FIXED_POINT` module logic.",
      "functions": [
        {
          "name": "_prompt_check_failure",
          "line": 15,
          "description": "Ask whether INST FFT execution should continue after a failed check.",
          "kind": "function"
        },
        {
          "name": "_run_check",
          "line": 22,
          "description": "Route check exceptions through the INST FFT Continue/Abort prompt.",
          "kind": "function"
        },
        {
          "name": "_run_state_check",
          "line": 33,
          "description": "Report state measurements and failures in one Resume/Abort pause.",
          "kind": "function"
        },
        {
          "name": "_pause_current_check",
          "line": 54,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_get_tec_current_config",
          "line": 65,
          "description": "Return and validate the configured FFT TEC current settings.",
          "kind": "function"
        },
        {
          "name": "_tec_current_in_fft_band",
          "line": 81,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_fresh_psu_sample",
          "line": 85,
          "description": "Get a fresh, smoothed PSU sample without draining the GUI plot queue.",
          "kind": "function"
        },
        {
          "name": "_tec_ramp_before_acquisition",
          "line": 94,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_read_ob_trps",
          "line": 105,
          "description": "Request fresh HK and return the 12-bit OB mechanism/motor/detector TRP ADUs.",
          "kind": "function"
        },
        {
          "name": "_mech_heater_allowed",
          "line": 122,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_det_heater_allowed",
          "line": 129,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_skip_heater_check",
          "line": 133,
          "description": "",
          "kind": "function"
        },
        {
          "name": "run_fft",
          "line": 147,
          "description": "Run INST FFT, pausing on each verified state with its errors and readings.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/INST_FFT.py",
      "package": "scripts_modules",
      "module": "INST_FFT",
      "description": "Provides `INST_FFT` module logic.",
      "functions": [
        {
          "name": "_prompt_check_failure",
          "line": 15,
          "description": "Ask whether INST FFT execution should continue after a failed check.",
          "kind": "function"
        },
        {
          "name": "_run_check",
          "line": 22,
          "description": "Route check exceptions through the INST FFT Continue/Abort prompt.",
          "kind": "function"
        },
        {
          "name": "_park_and_verify",
          "line": 33,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_state_check",
          "line": 43,
          "description": "Report state measurements and failures in one Resume/Abort pause.",
          "kind": "function"
        },
        {
          "name": "_pause_current_check",
          "line": 64,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_get_tec_current_config",
          "line": 75,
          "description": "Return and validate the configured FFT TEC current settings.",
          "kind": "function"
        },
        {
          "name": "_tec_current_in_fft_band",
          "line": 91,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_fresh_psu_sample",
          "line": 95,
          "description": "Get a fresh, smoothed PSU sample without draining the GUI plot queue.",
          "kind": "function"
        },
        {
          "name": "_tec_ramp_before_acquisition",
          "line": 104,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_read_ob_trps",
          "line": 115,
          "description": "Request fresh HK and return the 12-bit OB mechanism/motor/detector TRP ADUs.",
          "kind": "function"
        },
        {
          "name": "_mech_heater_allowed",
          "line": 132,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_det_heater_allowed",
          "line": 139,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_skip_heater_check",
          "line": 143,
          "description": "",
          "kind": "function"
        },
        {
          "name": "run_fft",
          "line": 157,
          "description": "Run INST FFT, pausing on each verified state with its errors and readings.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/INST_VOLTAGE_TEST.py",
      "package": "scripts_modules",
      "module": "INST_VOLTAGE_TEST",
      "description": "Provides `INST_VOLTAGE_TEST` module logic.",
      "functions": [
        {
          "name": "inst_voltage_mms_masks",
          "line": 19,
          "description": "Mask the MMS triggers that fire without an OB attached; always restore them on exit.\n\nMasks the out-of-limits OB voltages/temperatures, the EB raising OB_UNRESPONSIVE and\nRS485 errors from the empty OB link.",
          "kind": "function"
        },
        {
          "name": "run_inst_voltage_test",
          "line": 47,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/IN_RUSH.py",
      "package": "scripts_modules",
      "module": "IN_RUSH",
      "description": "Provides `IN_RUSH` module logic.",
      "functions": [
        {
          "name": "_run_state_check",
          "line": 31,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_checked",
          "line": 57,
          "description": "Ask whether to continue when an In-rush action raises, matching the FFT flow.",
          "kind": "function"
        },
        {
          "name": "_scope_arm_checkpoint",
          "line": 70,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_scope_save_checkpoint",
          "line": 85,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_request_hk_after_command",
          "line": 103,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_scoped_transition",
          "line": 108,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_psu_zero",
          "line": 182,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_set_inrush_psu_voltage",
          "line": 214,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_inrush_psu_voltage",
          "line": 218,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_safe_current_and_send_ret",
          "line": 256,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_capture_inrush_voltage_point",
          "line": 308,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_heater_transition",
          "line": 458,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_board_flag",
          "line": 505,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_tec_setpoint",
          "line": 540,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_check_acquisition_completion",
          "line": 558,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_configure_heaters",
          "line": 578,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_reset_to_safe_for_repeat",
          "line": 582,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_disable_heater_for_repeat",
          "line": 588,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_disable_board_for_repeat",
          "line": 596,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_reset_tec_for_repeat",
          "line": 604,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_execute_inrush_sequence",
          "line": 610,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_complete_homing_for_repeat",
          "line": 823,
          "description": "",
          "kind": "function"
        },
        {
          "name": "run_inrush_mode_transition",
          "line": 829,
          "description": "Run TPR-0030 section 13.16 with operator-controlled failure handling.",
          "kind": "function"
        },
        {
          "name": "_run_inrush_mode_transition",
          "line": 849,
          "description": "Run the In-rush sequence after validating its inputs.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/measurement_table.py",
      "package": "scripts_modules",
      "module": "measurement_table",
      "description": "Measurement tables, being potentially made up of two \"dark\" tables\nand a \"science\" table, are complicated. There's the possibility for\noverlap (with potential reverse movements) and driving the tables\nbackwards involves handling the dark tables differently. Transitions\nbetween the tables, and table startup, involves changing the initial\nmove, since that assumes a specific starting location, which may\nnot be the actual true case.",
      "functions": [],
      "classes": [
        {
          "name": "MeasurementTable",
          "line": 13,
          "description": "An encapsulation of how the EB does measurement tables.\n\nThe constructor takes a list of relative movements, in the form that Ben\nhas described (first move is relative to 1000, or 9640 if the table is\nbeing run in reverse).\n\nOptionally, you can hand it two more tables, dark0 and dark1, which will\nbe iterated as appropriate when scan() is called.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 27,
              "description": "Class constructor\n\nWe take a list of relative movements, assuming an origin of 1000,\nsince that's what a measurement table consists of. For all but the\nmost trivial operations, though, it's easier to work in terms of\nabsolute positions.\n\nOptionally, two \"dark\" tables can be specified and, during scanning,\nthese will be merged with the current table.",
              "kind": "method"
            },
            {
              "name": "absolute_table",
              "line": 75,
              "description": "Return the list of absolute positions resulting from this table.\n\nUsing itertools.accumulate, we can get a list of absolute positions\nfrom the relative positions in _table. itertools.accumulate, when\ngiven an initial position, inserts that position into the list. This\nis just what we want for normal tables. Dark tables need it\nstripping off.",
              "kind": "method"
            },
            {
              "name": "relative_table",
              "line": 90,
              "description": "Return the list of relative positions.\n\nWe'll return a copy so that modifications to the relative table\naren't propagated back into the class.",
              "kind": "method"
            },
            {
              "name": "from_abs_position_list",
              "line": 99,
              "description": "Alternative \"constructor\".\n\nFor the most part, it's easier for us to give the class a set of\nabsolute positions than to calculate the relative steps. So this\nclass method handles that.\n\nN.B. Positions can be supplied in any order, and they are\nsorted and de-duplicated before converting to relative movements.\nThis means that you can't specify duplicate positions through\nthis constructor. But it does make it very easy to merge pre-defined\nlists (e.g. when doing the \"fine grained\" bit around the chop\npoint).\n\nAlso N.B. If LOW or HIGH is present explicitly these will be\nrepresented as 0 step movements (only at the low end, for\ndark tables) in the relative table. I've decided this is the\nmost sensible way of doing things for this outlier case. In\npractise, to avoid backwards movements, we'll tend to skip the\nfirst and last items in a normal table. If we actually want those\npoints for some reason, having them explicitly present is probably\nless surprising.",
              "kind": "method"
            },
            {
              "name": "regular_steps_between",
              "line": 145,
              "description": "Alternative constructor.\n\nQuite a lot of our predefined tables are of the form \"between dark0\nand dark1 in regular intervals\". Let's have a helper function which\nimplements that.",
              "kind": "method"
            },
            {
              "name": "nyquist_steps_between",
              "line": 172,
              "description": "Alternative constructor.\n\nThis one generates steps between dark0 and dark1 in\nsteps that are determined by the specified LVF bandwidth, the\nover-sampling factor (nyquist_factor) and a calibrated function\nfor getting from motor steps to wavelength.",
              "kind": "method"
            },
            {
              "name": "scan",
              "line": 207,
              "description": "Run through the table, yielding movements and positions.\n\nIf dark0/dark1 are present, these will be iterated as needed.\n\nIf start and/or end is supplied, iteration over this table (not\ndarks) will only cover the specified range of positions. Calculated\npositions will, however, be calculated from the relevant starting\npoint. If end is lower than start, a reverse traversal is assumed.\n\nDarks are always traversed in full, in the direction and order\nimplied by start and end.\n\nstart_motor_steps, if supplied, supplies the absolute motor\nsteps position at the start of traversal, for relative movement\ncalculation. If not supplied, this assumes LOW, the outer endstop.",
              "kind": "method"
            },
            {
              "name": "__str__",
              "line": 280,
              "description": "Stringify the table as a list of relative movements.",
              "kind": "method"
            },
            {
              "name": "__len__",
              "line": 284,
              "description": "Return the number of entries in the table.\n\nAs would be seen by the EB - i.e. the number of relative movements.",
              "kind": "method"
            }
          ]
        },
        {
          "name": "MeasurementTable",
          "line": 548,
          "description": "An encapsulation of how the EB does measurement tables.\n\nThe constructor takes a list of relative movements, in the form that Ben\nhas described (first move is relative to 1000, or 9640 if the table is\nbeing run in reverse).\n\nOptionally, you can hand it two more tables, dark0 and dark1, which will\nbe iterated as appropriate when scan() is called.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 562,
              "description": "Class constructor\n\nWe take a list of relative movements, assuming an origin of 1000,\nsince that's what a measurement table consists of. For all but the\nmost trivial operations, though, it's easier to work in terms of\nabsolute positions.\n\nOptionally, two \"dark\" tables can be specified and, during scanning,\nthese will be merged with the current table.",
              "kind": "method"
            },
            {
              "name": "absolute_table",
              "line": 610,
              "description": "Return the list of absolute positions resulting from this table.\n\nUsing itertools.accumulate, we can get a list of absolute positions\nfrom the relative positions in _table. itertools.accumulate, when\ngiven an initial position, inserts that position into the list. This\nis just what we want for normal tables. Dark tables need it\nstripping off.",
              "kind": "method"
            },
            {
              "name": "relative_table",
              "line": 625,
              "description": "Return the list of relative positions.\n\nWe'll return a copy so that modifications to the relative table\naren't propagated back into the class.",
              "kind": "method"
            },
            {
              "name": "from_abs_position_list",
              "line": 634,
              "description": "Alternative \"constructor\".\n\nFor the most part, it's easier for us to give the class a set of\nabsolute positions than to calculate the relative steps. So this\nclass method handles that.\n\nN.B. Positions can be supplied in any order, and they are\nsorted and de-duplicated before converting to relative movements.\nThis means that you can't specify duplicate positions through\nthis constructor. But it does make it very easy to merge pre-defined\nlists (e.g. when doing the \"fine grained\" bit around the chop\npoint).\n\nAlso N.B. If LOW or HIGH is present explicitly these will be\nrepresented as 0 step movements (only at the low end, for\ndark tables) in the relative table. I've decided this is the\nmost sensible way of doing things for this outlier case. In\npractise, to avoid backwards movements, we'll tend to skip the\nfirst and last items in a normal table. If we actually want those\npoints for some reason, having them explicitly present is probably\nless surprising.",
              "kind": "method"
            },
            {
              "name": "regular_steps_between",
              "line": 674,
              "description": "Alternative constructor.\n\nQuite a lot of our predefined tables are of the form \"between dark0\nand dark1 in regular intervals\". Let's have a helper function which\nimplements that.",
              "kind": "method"
            },
            {
              "name": "nyquist_steps_between",
              "line": 697,
              "description": "Alternative constructor.\n\nThis one generates steps between dark0 and dark1 in\nsteps that are determined by the specified LVF bandwidth, the\nover-sampling factor (nyquist_factor) and a calibrated function\nfor getting from motor steps to wavelength.",
              "kind": "method"
            },
            {
              "name": "scan",
              "line": 734,
              "description": "Run through the table, yielding movements and positions.\n\nIf dark0/dark1 are present, these will be iterated as needed.\n\nIf start and/or end is supplied, iteration over this table (not\ndarks) will only cover the specified range of positions. Calculated\npositions will, however, be calculated from the relevant starting\npoint. If end is lower than start, a reverse traversal is assumed.\n\nDarks are always traversed in full, in the direction and order\nimplied by start and end.\n\nstart_motor_steps, if supplied, supplies the absolute motor\nsteps position at the start of traversal, for relative movement\ncalculation. If not supplied, this assumes LOW, the outer endstop.",
              "kind": "method"
            },
            {
              "name": "__str__",
              "line": 807,
              "description": "Stringify the table as a list of relative movements.",
              "kind": "method"
            },
            {
              "name": "__len__",
              "line": 811,
              "description": "Return the number of entries in the table.\n\nAs would be seen by the EB - i.e. the number of relative movements.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/scripts_modules/MMS_MASK_LIVE_TEST.py",
      "package": "scripts_modules",
      "module": "MMS_MASK_LIVE_TEST",
      "description": "Live MMS check: EB faults must still trigger the MMS while the INST_VOLTAGE_TEST masks are active.\n\nRun from the GUI menu in EB mode with MMS enabled and EB-only / no-OB test mode\nselected before power-up. Wait for any previous shutdown to finish, select test\nmode, reset the latch and power the EB at nominal conditions. The operator picks one case;\nthe script applies the INST_VOLTAGE_TEST masks and induces that fault:\n\n* EB out-of-bounds cases tighten the live MMS alarm limit for one EB parameter\n  just below its current reading, so the real HK reading trips the MMS.\n* EB error-flag and POST cases inject a copy of the latest HK packet with the\n  flag set into the HK queue (software injection: this proves the EGSE MMS\n  path, not EB firmware fault detection).\n* The masked-flags control case injects only the masked flags and expects no trip.\n\nA real trip is a real MMS action: the script is aborted, SAFE/RET are sent and\nthe PSU outputs are switched off. Only one trip is possible per run; use Reset\nLatch in the menu before the next run. Limits and masks are always restored.\nMMS remains enabled throughout preparation, selection and cleanup. The session\ntest mode stays selected between runs; disable it before normal OB operation.",
      "functions": [
        {
          "name": "_cases",
          "line": 55,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_error_flags_value",
          "line": 83,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_injected_hk",
          "line": 92,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_report",
          "line": 105,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_mms_settled",
          "line": 110,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_preflight",
          "line": 114,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_trip",
          "line": 131,
          "description": "",
          "kind": "function"
        },
        {
          "name": "run_mms_mask_live_test",
          "line": 150,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "Case",
          "line": 45,
          "description": "",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/scripts_modules/OB_ACQ.py",
      "package": "scripts_modules",
      "module": "OB_ACQ",
      "description": "Provides `OB_ACQ` module logic.",
      "functions": [
        {
          "name": "read_psu_channels",
          "line": 27,
          "description": "Allow the PSU monitor to publish a post-transition sample before checks.",
          "kind": "function"
        },
        {
          "name": "report_check",
          "line": 33,
          "description": "Use the OB FFT operator decision flow for every grouped check failure.",
          "kind": "function"
        },
        {
          "name": "_run_checked",
          "line": 39,
          "description": "Route direct check exceptions through the OB FFT operator decision.",
          "kind": "function"
        },
        {
          "name": "_run_ob_transaction",
          "line": 69,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_confirm_stage_2_start",
          "line": 81,
          "description": "Block until the user confirms Stage 2 via a UI dialog. Switches off the PSU on cancellation.",
          "kind": "function"
        },
        {
          "name": "run_OB_ACQ",
          "line": 99,
          "description": "Run both OB-only FFT stages in the order defined by the test notes.",
          "kind": "function"
        },
        {
          "name": "fft_stage_2",
          "line": 137,
          "description": "Stage 2 : ROVTherm and TEC Sci ACQ",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_PromptingCommandChecks",
          "line": 51,
          "description": "Add the OB FFT Continue/Abort policy to CommandChecks operations.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 54,
              "description": "",
              "kind": "method"
            },
            {
              "name": "__getattr__",
              "line": 57,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/scripts_modules/OB_FFT.py",
      "package": "scripts_modules",
      "module": "OB_FFT",
      "description": "Provides `OB_FFT` module logic.",
      "functions": [
        {
          "name": "read_psu_channels",
          "line": 39,
          "description": "Allow the PSU monitor to publish a post-transition sample before checks.",
          "kind": "function"
        },
        {
          "name": "report_check",
          "line": 45,
          "description": "Use the OB FFT operator decision flow for every grouped check failure.",
          "kind": "function"
        },
        {
          "name": "_run_checked",
          "line": 51,
          "description": "Route direct check exceptions through the OB FFT operator decision.",
          "kind": "function"
        },
        {
          "name": "_run_ob_transaction",
          "line": 81,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_wait_for_thermal_response",
          "line": 93,
          "description": "Poll HK until every heated TRP rises by the configured ADU step, or the timeout expires.",
          "kind": "function"
        },
        {
          "name": "_confirm_stage_2_start",
          "line": 138,
          "description": "Block until the user confirms Stage 2 via a UI dialog. Switches off the PSU on cancellation.",
          "kind": "function"
        },
        {
          "name": "_confirm_light_reading",
          "line": 152,
          "description": "Ask whether the upcoming science scan is a light reading.",
          "kind": "function"
        },
        {
          "name": "run_OB_fft",
          "line": 166,
          "description": "Run both OB-only FFT stages in the order defined by the test notes.",
          "kind": "function"
        },
        {
          "name": "fft_stage_1",
          "line": 191,
          "description": "Stage 1 : Idle Checks",
          "kind": "function"
        },
        {
          "name": "fft_stage_2",
          "line": 708,
          "description": "Stage 2 : ROVTherm and TEC Sci ACQ",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_PromptingCommandChecks",
          "line": 63,
          "description": "Add the OB FFT Continue/Abort policy to CommandChecks operations.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 66,
              "description": "",
              "kind": "method"
            },
            {
              "name": "__getattr__",
              "line": 69,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/scripts_modules/ob_sci_replay.py",
      "package": "scripts_modules",
      "module": "ob_sci_replay",
      "description": "Replay an OB science log through the running UI's live SCI pipeline.\n\nRun this module through the application's normal script runner so it shares\n``egse_config.sci_queue`` with the UI telemetry poller. Running it as a separate OS\nprocess would create a separate in-memory queue and cannot update the UI.",
      "functions": [
        {
          "name": "run_OB_sci_replay",
          "line": 15,
          "description": "Queue every valid measurement in an OB ``*_SCI.LOG`` for stitching.\n\nArgs:\n    log_path: Path to the OB science log to replay.\n    info_log_path: Optional matching INFO log. If omitted, the matching\n        ``*_INFO.log`` beside the SCI log is selected automatically.\n        Completed OB SCI capture windows become separate stitched scans;\n        DAC-offset readings outside those windows are excluded.\n    point_delay_s: Delay between points, allowing the UI to update as if\n        telemetry were arriving live. Use ``0`` for the fastest replay.\n    label: Name stored on the resulting stitched scan packet.\n\nReturns:\n    Number of science measurements written to the live SCI queue.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/scripts_modules/sci_acq.py",
      "package": "scripts_modules",
      "module": "sci_acq",
      "description": "Sequences for use by ABU.",
      "functions": [
        {
          "name": "_run_with_port_lock",
          "line": 41,
          "description": "Run an operation under the shared port lock when one is supplied.\n\nKept transaction-scoped (never around a whole scan/movement loop) so the\nshared serial port stays available to other threads between operations.",
          "kind": "function"
        },
        {
          "name": "_run_transaction",
          "line": 53,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_with_failure_popup",
          "line": 60,
          "description": "",
          "kind": "function"
        },
        {
          "name": "find_dac_offset",
          "line": 69,
          "description": "Perform binary chop on a DAC offset.\n\nThis function tries to find a DAC offset which results in a high gain output close\nto the value or target_output. The sensor that's *not* being configured has its gain\nvalue set to fixed_offset, while binary chop is used to find a suitable offset for\nthe sensor that *is* being configured.\n\nThe offset is returned, and the instrument is left configured with that offset.\n\n:param port: The serial port for comms with the instrument\n:param sensor_name: \"MWIR\" or \"SWIR\" - which sensor we're calibrating\n:param target_output: The output value we're aiming for\n:param fixed_offset: The fixed value that the other sensor will take during the chop.\n:param max_miss: If the final value is more than this distance from the target output, report a problem.\n:return: The DAC offset that gives an output closest to the target value.",
          "kind": "function"
        },
        {
          "name": "choose_dac_offsets",
          "line": 163,
          "description": "Select SWIR and MWIR DAC offsets using the targets for the reading condition.",
          "kind": "function"
        },
        {
          "name": "_scan_step",
          "line": 230,
          "description": "Move (if needed) and take a science + HK reading at the resulting position.",
          "kind": "function"
        },
        {
          "name": "measurement_scan",
          "line": 257,
          "description": "Perform a basic Enfys science measurement scan.\n\nUses the same command primitives as the OB background checks (CommandChecks\nfor homing/movement, request_hk/request_science for telemetry) so this scan\nis serialized against the shared port_lock the same way as the rest of the\nOB qualification flow, rather than issuing raw commands of its own.\n\nHomes and Calibrates to Base\nGoes to the Outer\nDrives across the whole range of the mechanism using the step_spacing specified in the function\nHalts once Base Stop is reached",
          "kind": "function"
        },
        {
          "name": "measurement_scan_async",
          "line": 334,
          "description": "Launch a science scan in a background thread while respecting the shared serial lock.",
          "kind": "function"
        },
        {
          "name": "_check_reported_dac_offsets",
          "line": 356,
          "description": "",
          "kind": "function"
        },
        {
          "name": "verify_dac_offset",
          "line": 383,
          "description": "Verify the applied calibration offsets in both SCI and HK telemetry.",
          "kind": "function"
        },
        {
          "name": "verify_sci_readings",
          "line": 432,
          "description": "Verify five samples for each diode at its dark position.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_ScanLogFilter",
          "line": 21,
          "description": "",
          "bases": [
            "Filter"
          ],
          "methods": [
            {
              "name": "filter",
              "line": 22,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/scripts_modules/sequences.py",
      "package": "scripts_modules",
      "module": "sequences",
      "description": "Provides `sequences` module logic.",
      "functions": [
        {
          "name": "_hk",
          "line": 14,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_sci",
          "line": 18,
          "description": "",
          "kind": "function"
        },
        {
          "name": "power_up",
          "line": 23,
          "description": "",
          "kind": "function"
        },
        {
          "name": "mech_heater_test",
          "line": 53,
          "description": "",
          "kind": "function"
        },
        {
          "name": "parse_hk",
          "line": 74,
          "description": "",
          "kind": "function"
        },
        {
          "name": "check_sci",
          "line": 144,
          "description": "",
          "kind": "function"
        },
        {
          "name": "check_sci_vs_hk",
          "line": 166,
          "description": "",
          "kind": "function"
        },
        {
          "name": "hk_approx_cal",
          "line": 194,
          "description": "Request a HK packet and provide an approximate calibration of all analogue parameters.",
          "kind": "function"
        },
        {
          "name": "increasing_torque_test",
          "line": 219,
          "description": "Perform a motor torque test by incrementally increasing the motor current until the motor moves.",
          "kind": "function"
        },
        {
          "name": "torque_test",
          "line": 243,
          "description": "Perform a motor torque test by incrementally increasing the motor current until the motor moves.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_background_checks.py",
      "package": "tests",
      "module": "test_background_checks",
      "description": "Provides `test_background_checks` module logic.",
      "functions": [
        {
          "name": "_hk",
          "line": 28,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_generic_hk_power_heater_and_motor_checks_pass",
          "line": 50,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_boot_motor_params_are_not_treated_as_nominal",
          "line": 57,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_check_hk_can_skip_repeat_logging",
          "line": 65,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_state_uses_active_motor_params",
          "line": 76,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_science",
          "line": 94,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_sci_temperature_conversion_uses_shared_resistance_calibration",
          "line": 128,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_check_rejects_invalid_temperature",
          "line": 135,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_check_can_defer_temperature_limits",
          "line": 140,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_check_requires_every_tmstruct_field",
          "line": 146,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_check_rejects_error_and_wrong_command",
          "line": 152,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_check_rejects_out_of_range_science_value",
          "line": 157,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mechanism_current_uses_upper_12_bit_adu_value",
          "line": 162,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mechanism_current_zero_check_reports_adu",
          "line": 168,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mechanism_heater_offset_is_not_subtracted_from_net_hk_reading",
          "line": 177,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mechanism_idle_allows_nonzero_idle_current",
          "line": 183,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_check_ob_state_uses_zero_threshold_when_mechanism_is_powered_off",
          "line": 195,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_check_ob_state_uses_idle_threshold_for_state5",
          "line": 209,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_motor_hold_current_accepts_phase_dependent_nonzero_current",
          "line": 225,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_motor_hold_current_rejects_zero_band_current",
          "line": 232,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_last_command_mismatch_is_reported",
          "line": 241,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_move_validates_active_state_while_moving",
          "line": 247,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_move_validates_all_samples_across_whole_motion",
          "line": 288,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_move_wait_aborts_when_script_stop_is_requested",
          "line": 333,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_move_to_absolute_position_rejects_no_motion",
          "line": 349,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_movement_speed_is_calculated_from_steps_and_time",
          "line": 360,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_movement_time_is_checked_with_two_second_tolerance",
          "line": 365,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_psu_channels_skips_when_lock_is_busy",
          "line": 372,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_switch_psu_can_switch_only_one_channel",
          "line": 387,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_switch_psu_defaults_to_all_outputs",
          "line": 405,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_set_psu_channel_voltage_uses_selected_channel",
          "line": 423,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_psu_channels_uses_latest_cached_sample_when_queue_is_empty",
          "line": 441,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_dark_science_checks_all_configured_measurements",
          "line": 475,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_dark_science_rejects_missing_channel",
          "line": 489,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_dark_offset_all_zero_is_not_treated_as_failure",
          "line": 503,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_state_current_checks_only_configured_rails",
          "line": 533,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_current_profile_sums_active_components",
          "line": 541,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_all_reported_state_profiles_include_every_active_component",
          "line": 545,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_current_profile_includes_movement_component",
          "line": 553,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_moving_current_profile_uses_live_motor_setting",
          "line": 566,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_component_current_profile_checks_all_ob_rails",
          "line": 577,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_state_expected_ch3_includes_powered_heated_board_load",
          "line": 589,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_state_current_reports_out_of_range_rail",
          "line": 599,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_state_current_can_skip_when_psu_is_disabled",
          "line": 607,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_complete_ob_state_checks_hk_and_current_together",
          "line": 611,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_complete_ob_state_rejects_wrong_ob_state",
          "line": 622,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_measurement_scan_can_be_started_in_background",
          "line": 631,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_measurement_scan_async_respects_shared_port_lock",
          "line": 646,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_fake_dac_instrument",
          "line": 674,
          "description": "Simulated detector whose HIGH readings depend on the applied DAC offsets.",
          "kind": "function"
        },
        {
          "name": "test_verify_sci_readings_checks_each_diode_at_its_dark_position",
          "line": 694,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_verify_sci_readings_rejects_high_gain_values_outside_calibration",
          "line": 735,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_verify_sci_readings_uses_configured_dark_positions_and_chop_targets",
          "line": 761,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_verify_sci_readings_routes_failures_through_popup_callbacks",
          "line": 792,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_verify_dac_offset_checks_science_and_hk_echoes",
          "line": 822,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_find_dac_offset_defers_temperature_limits_during_binary_chop",
          "line": 838,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_choose_dac_offsets_reapplies_and_verifies_selected_pair",
          "line": 857,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_choose_dac_offsets_uses_light_offset_targets",
          "line": 884,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_choose_dac_offsets_uses_configured_binary_chop_targets",
          "line": 911,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_choose_dac_offsets_rejects_out_of_range_selection_before_applying",
          "line": 939,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_abu_chop",
          "line": 962,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_ob_fft_chop",
          "line": 972,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_fft_dac_chop_matches_abu_sequences",
          "line": 994,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_fake_scan_instrument",
          "line": 1002,
          "description": "Simulated mechanism: every move completes immediately; records the command sequence.",
          "kind": "function"
        },
        {
          "name": "test_ob_fft_measurement_scan_matches_abu_measurement_scan",
          "line": 1033,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_measurement_scan_stops_on_fault_without_handler",
          "line": 1064,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_measurement_scan_routes_check_failures_to_popup_callback",
          "line": 1080,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_command_checks_timing.py",
      "package": "tests",
      "module": "test_command_checks_timing",
      "description": "Provides `test_command_checks_timing` module logic.",
      "functions": [
        {
          "name": "test_power_waits_for_requested_hk_state_instead_of_failing_first_sample",
          "line": 8,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_console_input_widget.py",
      "package": "tests",
      "module": "test_console_input_widget",
      "description": "Provides `test_console_input_widget` module logic.",
      "functions": [
        {
          "name": "test_resolve_command_handler_prefers_ob_backend_in_ob_mode",
          "line": 5,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_resolve_command_handler_prefers_eb_backend_in_eb_mode",
          "line": 11,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_command_params_accepts_space_and_comma_separators",
          "line": 17,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_dispatch_ob_tc_rejects_missing_serial_handle",
          "line": 23,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_dispatch_ob_tc_rejects_worker_with_missing_port",
          "line": 42,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_cyclic_hk.py",
      "package": "tests",
      "module": "test_cyclic_hk",
      "description": "Provides `test_cyclic_hk` module logic.",
      "functions": [
        {
          "name": "_wait_until",
          "line": 9,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_cyclic_hk_does_not_queue_a_backlog",
          "line": 18,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_disabling_cancels_a_queued_request",
          "line": 39,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_cyclic_hk_waits_until_ready",
          "line": 51,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_interval_validation",
          "line": 72,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_ebtcs_flow_control.py",
      "package": "tests",
      "module": "test_ebtcs_flow_control",
      "description": "Provides `test_ebtcs_flow_control` module logic.",
      "functions": [
        {
          "name": "test_gate_send_sleeps_while_paused",
          "line": 6,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_paused_script_does_not_block_manual_safe_or_psu_ret",
          "line": 21,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_aborted_script_does_not_abort_manual_commands",
          "line": 68,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_safe_reports_send_failure_and_does_not_send_ret",
          "line": 92,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_safe_reports_ret_failure",
          "line": 105,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_eb_packet_flag_decoding.py",
      "package": "tests",
      "module": "test_eb_packet_flag_decoding",
      "description": "Provides `test_eb_packet_flag_decoding` module logic.",
      "functions": [
        {
          "name": "_pack_flags",
          "line": 8,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_make_hk_packet",
          "line": 15,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_decodes_warning_error_and_fdir_bitmaps",
          "line": 23,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_decodes_ongoing_process_flags_with_any_bit",
          "line": 56,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_ongoing_process_any_clears_when_zero",
          "line": 67,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_all_zero_bitmaps_decode_to_zero",
          "line": 79,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_decodes_first_and_last_named_bitmap_bits",
          "line": 90,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_decodes_ob_and_motor_error_bytes",
          "line": 107,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_parse_eb_hk_rejects_truncated_packet",
          "line": 121,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_block_length_handles_short_and_complete_headers",
          "line": 128,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trim_sci_packet_uses_declared_block_length",
          "line": 136,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trim_sci_packet_preserves_packet_shorter_than_declared_length",
          "line": 146,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_eb_packet_utility_helpers.py",
      "package": "tests",
      "module": "test_eb_packet_utility_helpers",
      "description": "Provides `test_eb_packet_utility_helpers` module logic.",
      "functions": [
        {
          "name": "_payload",
          "line": 39,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_patch_packet_decoders",
          "line": 44,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_latest_hk_and_psu_caches_round_trip",
          "line": 79,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_latest_post_cache_round_trip",
          "line": 93,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_wait_for_fresh_post_returns_new_cached_packet",
          "line": 106,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_wait_for_fresh_hk_returns_none_on_timeout",
          "line": 124,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_wait_for_fresh_hk_returns_latest_value",
          "line": 133,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_pkt_processes_all_packet_types_and_skips_bad_rows",
          "line": 147,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_rs422_replay_returns_timestamped_gui_telemetry",
          "line": 202,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_rs422_replay_rejects_packet_without_preceding_timestamp",
          "line": 235,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_read_pkt_latest_only_prefers_latest_packet_of_each_type",
          "line": 247,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_rereading_latest_hk_does_not_publish_duplicate_or_advance_sequence",
          "line": 283,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_post_packet_identity_distinguishes_new_identical_packets_from_rereads",
          "line": 307,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_simple_packet_decoders_wrap_unpacked_fields",
          "line": 330,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_science_header_decoders_preserve_payload",
          "line": 338,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_sci_data_points_handles_missing_negative_and_short_payloads",
          "line": 353,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_sci_data_points_decodes_points_and_ignores_remainder",
          "line": 368,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_sci_data_points_accepts_integer_payload",
          "line": 384,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_merge_sci_data_packet_preserves_empty_payload",
          "line": 400,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_merge_sci_data_packet_exposes_first_point_and_all_points",
          "line": 414,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trim_sci_packet_returns_short_header_unchanged",
          "line": 434,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_thermistor_invalid_top_end_returns_nan",
          "line": 441,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_thermistor_nominal_conversion_is_finite",
          "line": 445,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_thermistor_invalid_values_return_nan",
          "line": 450,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_thermistor_nominal_conversion_is_finite",
          "line": 454,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_CaptureQueue",
          "line": 13,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 14,
              "description": "",
              "kind": "method"
            },
            {
              "name": "put",
              "line": 17,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "_FakeEvent",
          "line": 21,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 22,
              "description": "",
              "kind": "method"
            },
            {
              "name": "clear",
              "line": 28,
              "description": "",
              "kind": "method"
            },
            {
              "name": "wait",
              "line": 31,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set",
              "line": 35,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/tests/test_emc_he.py",
      "package": "tests",
      "module": "test_emc_he",
      "description": "Provides `test_emc_he` module logic.",
      "functions": [
        {
          "name": "test_emc_he_verifies_tec_setpoint_from_fresh_hk",
          "line": 10,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_emc_he_fails_if_no_fresh_hk_after_setpoint",
          "line": 37,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_hk_conversions.py",
      "package": "tests",
      "module": "test_hk_conversions",
      "description": "Provides `test_hk_conversions` module logic.",
      "functions": [
        {
          "name": "test_decode_field_uses_registered_conversion",
          "line": 11,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_field_accepts_numeric_strings",
          "line": 24,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_field_returns_none_for_unknown_missing_or_invalid_values",
          "line": 41,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_decode_field_returns_none_when_conversion_rejects_value",
          "line": 56,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_inadvertent_switch_off.py",
      "package": "tests",
      "module": "test_inadvertent_switch_off",
      "description": "Provides `test_inadvertent_switch_off` module logic.",
      "functions": [
        {
          "name": "test_boot_to_safe_sends_ret_and_hk_immediately_after_psu_on",
          "line": 10,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_psu_off_requires_fresh_zero_current_sample",
          "line": 57,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state_check_failure_asks_to_continue_and_continues_when_approved",
          "line": 91,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_psu_off_failure_continues_when_operator_approves",
          "line": 112,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_psu_off_waits_for_current_to_settle_before_verifying",
          "line": 138,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_motion_detection_switches_psu_off_without_operator_pause",
          "line": 166,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_motion_must_remain_continuous_for_five_seconds",
          "line": 198,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_fixed_point_switches_off_only_when_acquisition_is_stationary",
          "line": 229,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_acquisition_setup_configures_flight_heaters_and_enables_them_before_acq",
          "line": 278,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_board_and_homing_preparation_does_not_check_state_before_heaters",
          "line": 327,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_runner_executes_all_four_power_cycles_in_order",
          "line": 363,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_inst_fft_state_pauses.py",
      "package": "tests",
      "module": "test_inst_fft_state_pauses",
      "description": "Provides `test_inst_fft_state_pauses` module logic.",
      "functions": [
        {
          "name": "test_inst_heater_checks_use_eb_config_cutoff",
          "line": 12,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state_check_pauses_with_actual_readings_and_errors",
          "line": 22,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state_check_exception_is_a_failed_pause",
          "line": 41,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state_check_abort_does_not_open_another_pause",
          "line": 55,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_failed_result_without_error_output_still_pauses_as_failed",
          "line": 66,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_sci_toggle_check_rejects_enabled_toggle",
          "line": 75,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_park_check_waits_for_fresh_parked_flag",
          "line": 91,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ret_report_collects_current_and_packet_results",
          "line": 109,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_pull_post_after_ret_does_not_consume_ui_packet_queue",
          "line": 133,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_pull_post_after_ret_can_require_fresh_packet_without_draining_ui_queue",
          "line": 145,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_power_state_can_require_fresh_hk_without_consuming_gui_queue",
          "line": 162,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_power_state_report_uses_the_verified_samples",
          "line": 190,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state7_uses_windowed_psu_check_and_motion_samples",
          "line": 219,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state7_window_uses_median_of_moving_psu_samples",
          "line": 264,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_inst_fft_pauses_for_every_state_check",
          "line": 302,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_inst_voltage_mms_masking.py",
      "package": "tests",
      "module": "test_inst_voltage_mms_masking",
      "description": "Regression tests: EB faults must still trigger MMS while INST_VOLTAGE_TEST masks are active.\n\nINST_VOLTAGE_TEST runs without an OB attached, so it masks the OB limit checks,\nOB_UNRESPONSIVE and the RS485 error flags. These tests run the real script with\nhardware calls stubbed, inject faulted HK at the script's pause point (when the\nmasks are live) and assert that every EB out-of-bounds condition and every\nunmasked EB error still produces an MMS trigger.",
      "functions": [
        {
          "name": "_eb_out_of_bounds_cases",
          "line": 55,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_hk",
          "line": 66,
          "description": "",
          "kind": "function"
        },
        {
          "name": "inst_voltage_harness",
          "line": 89,
          "description": "Run INST_VOLTAGE_TEST with stubbed hardware; ``on_pause`` runs while its masks are live.",
          "kind": "function"
        },
        {
          "name": "_reasons_during_test",
          "line": 123,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_nominal_eb_without_ob_does_not_trigger_mms",
          "line": 128,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_masks_are_restored_after_test",
          "line": 134,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_script_mask_context_preserves_previous_masks_and_session_mode",
          "line": 148,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_out_of_bounds_still_triggers_mms",
          "line": 173,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_tec_rail_out_of_bounds_requests_tec_pre_action",
          "line": 182,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_unmasked_eb_error_flag_still_triggers_mms",
          "line": 194,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_masked_flags_alone_do_not_trigger_mms",
          "line": 203,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_post_error_flags_still_trigger_mms",
          "line": 209,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_fault_during_test_aborts_script_and_shuts_down_psu",
          "line": 215,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_Logger",
          "line": 265,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "warning",
              "line": 266,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/tests/test_in_rush_script.py",
      "package": "tests",
      "module": "test_in_rush_script",
      "description": "Provides `test_in_rush_script` module logic.",
      "functions": [
        {
          "name": "test_hk_request_waits_for_command_to_settle",
          "line": 10,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_scoped_transition_arms_before_command_and_saves_before_check",
          "line": 24,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_scoped_transition_prompts_and_aborts_after_failed_verification",
          "line": 82,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_state_check_continues_when_operator_overrides_failure",
          "line": 120,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_scoped_transition_resets_baseline_before_repeating",
          "line": 141,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_inrush_voltage_point_leaves_nominal_psu_on_and_sends_ret_automatically",
          "line": 179,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_inrush_repeat_prompt_happens_before_power_off",
          "line": 280,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_voltage_verification_ignores_off_and_transient_readbacks",
          "line": 338,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_default_inrush_setup_file_is_repository_resource",
          "line": 355,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_main_com_port_protection.py",
      "package": "tests",
      "module": "test_main_com_port_protection",
      "description": "Provides `test_main_com_port_protection` module logic.",
      "functions": [
        {
          "name": "test_validate_com_port_selection_rejects_duplicate_ports",
          "line": 6,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_validate_com_port_selection_allows_duplicate_when_psu_disabled",
          "line": 11,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_validate_com_port_selection_normalizes_whitespace_and_case",
          "line": 15,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_menu_safe_tc.py",
      "package": "tests",
      "module": "test_menu_safe_tc",
      "description": "Provides `test_menu_safe_tc` module logic.",
      "functions": [
        {
          "name": "test_mms_live_script_visibility_uses_config_flag",
          "line": 12,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_script_entry_point_receives_ob_acq_settings",
          "line": 22,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_acq_passes_settings_to_each_stage",
          "line": 43,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_manual_safe_runs_off_ui_thread_and_reports_result",
          "line": 61,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_manual_safe_reports_exception",
          "line": 89,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_mms_mask_live_script.py",
      "package": "tests",
      "module": "test_mms_mask_live_script",
      "description": "Tests for the live GUI MMS mask script, with the GUI HK poll loop simulated.",
      "functions": [
        {
          "name": "_live_hk",
          "line": 33,
          "description": "Nominal EB HK with no OB attached: masked flags asserted and OB readings out of limits.",
          "kind": "function"
        },
        {
          "name": "gui",
          "line": 51,
          "description": "Simulated GUI: each script sleep runs one HK poll tick of the real MMS trigger logic.",
          "kind": "function"
        },
        {
          "name": "_run",
          "line": 95,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_each_fault_case_triggers_mms_and_restores",
          "line": 102,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_control_case_does_not_trip",
          "line": 119,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_test_mode_required_before_running",
          "line": 126,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_session_mode_masks_no_ob_faults_before_script_runs",
          "line": 136,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_limit_case_without_live_reading_is_aborted",
          "line": 143,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_preflight_blocks_unsafe_runs",
          "line": 164,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_cancelled_confirmation_changes_nothing",
          "line": 182,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_remains_enabled_during_selection_and_cleanup",
          "line": 192,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_rechecks_latch_after_selection",
          "line": 212,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_existing_fault_aborts_before_inducing",
          "line": 227,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_turning_mode_off_restores_no_ob_triggers",
          "line": 237,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_enabling_mode_preserves_mms_and_trip_latch",
          "line": 248,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode_change_blocked_during_script_or_shutdown",
          "line": 262,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_cannot_enable_test_mode_in_standalone_ob_mode",
          "line": 273,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_restores_limits_after_operator_abort_without_disabling_mms",
          "line": 283,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_monitoring_limit_conversions.py",
      "package": "tests",
      "module": "test_monitoring_limit_conversions",
      "description": "Provides `test_monitoring_limit_conversions` module logic.",
      "functions": [
        {
          "name": "_assert_decoded_pair_matches_limits",
          "line": 14,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_linear_conversion_based_adu_limits_match_real_limits",
          "line": 83,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_thermistor_adu_limits_match_real_limits",
          "line": 100,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_thermistor_adu_limits_match_real_limits",
          "line": 117,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_metrics_specs_are_wired_to_reference_limit_constants",
          "line": 125,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mechanism_current_metric_decodes_packed_raw_value",
          "line": 183,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_pair_accepts_open_ended_bounds",
          "line": 204,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_pair_rejects_non_pairs",
          "line": 216,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_pair_rejects_reversed_bounds",
          "line": 221,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_pair_rejects_non_numeric_endpoints",
          "line": 227,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_unknown_monitoring_limit_key_raises_clear_error",
          "line": 232,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_mms_limit_mapping_uses_correct_fpga_rails",
          "line": 237,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recommended_ob_voltage_plot_limits_enclose_alarm_bounds",
          "line": 255,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recommended_plot_limits_rejects_missing_display_bounds",
          "line": 275,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recommended_plot_limits_rejects_open_ended_only_bounds",
          "line": 280,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_metric_limit_kwargs_returns_all_four_registry_fields",
          "line": 293,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_display_maps_only_include_configured_modes",
          "line": 309,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_monitoring_limit_display_maps_can_be_empty",
          "line": 325,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_config_pair_reports_missing_limit",
          "line": 332,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_required_reports_missing_bounds",
          "line": 337,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_required_finite_rejects_open_bounds",
          "line": 343,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recommended_real_plot_limits_use_default_minimum_padding",
          "line": 348,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recommended_adu_plot_limits_use_default_padding_and_adc_clamp",
          "line": 361,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_ob_log_replay.py",
      "package": "tests",
      "module": "test_ob_log_replay",
      "description": "Provides `test_ob_log_replay` module logic.",
      "functions": [
        {
          "name": "_packet",
          "line": 16,
          "description": "",
          "kind": "function"
        },
        {
          "name": "recording",
          "line": 24,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_commands_are_strict_and_mismatch_does_not_advance",
          "line": 57,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_housekeeping_polling_uses_timeline_without_consuming_commands",
          "line": 68,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_real_science_parser_and_temperature_deferral_work_with_replay",
          "line": 80,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_missing_response_is_explicit",
          "line": 97,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_restart_resets_cursor_and_failed_load_preserves_recording",
          "line": 106,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_legacy_psu_samples_do_not_fabricate_channel_four",
          "line": 118,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_publish_psu_uses_normal_gui_queue_and_cache",
          "line": 135,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_replay_startup_never_initializes_physical_ports",
          "line": 156,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_ob_serial_worker.py",
      "package": "tests",
      "module": "test_ob_serial_worker",
      "description": "Provides `test_ob_serial_worker` module logic.",
      "functions": [
        {
          "name": "test_worker_uses_shared_port_lock_for_complete_transaction",
          "line": 8,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_running_transaction_cannot_be_cancelled_and_worker_survives",
          "line": 26,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_plot_all.py",
      "package": "tests",
      "module": "test_plot_all",
      "description": "Provides `test_plot_all` module logic.",
      "functions": [
        {
          "name": "test_discover_rs422_logs_recursively_expands_folders_and_deduplicates",
          "line": 18,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_discover_rs422_logs_retains_directly_selected_nonstandard_log",
          "line": 35,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode0_times_interpolate_from_hk_motor_positions",
          "line": 42,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_sci_temperatures_are_converted_and_keep_packet_timestamps",
          "line": 61,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode0_interpolation_handles_reverse_motor_motion",
          "line": 73,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode1_time_is_not_replaced_by_hk_interpolation",
          "line": 91,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode0_packet_ends_at_its_sat_timestamp",
          "line": 104,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_clicking_a_data_point_does_not_open_overlapping_error_popup",
          "line": 123,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_clicking_away_from_data_point_still_opens_error_popup",
          "line": 166,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_psu_widget_eb_ret_tc.py",
      "package": "tests",
      "module": "test_psu_widget_eb_ret_tc",
      "description": "Provides `test_psu_widget_eb_ret_tc` module logic.",
      "functions": [
        {
          "name": "test_should_send_ret_tc_for_eb_enable",
          "line": 6,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_emit_eb_ret_tc_for_psu_toggle_sends_ret",
          "line": 14,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_emit_eb_ret_tc_uses_psu_mode_state_when_mode_missing",
          "line": 35,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_emit_eb_ret_tc_for_psu_toggle_skips_non_enable",
          "line": 54,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ui_element_guard_skips_deleted_clients",
          "line": 70,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_set_component_busy_skips_deleted_component",
          "line": 82,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_rs422_excel_extractor.py",
      "package": "tests",
      "module": "test_rs422_excel_extractor",
      "description": "Provides `test_rs422_excel_extractor` module logic.",
      "functions": [
        {
          "name": "test_convert_hk_includes_tec_current_and_peltier_temperature",
          "line": 11,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_summary_headers_include_tec_current_and_peltier_temperature",
          "line": 24,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_group_rows_by_test_matrix_keeps_non_matrix_sft_runs",
          "line": 29,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_tec_at_setpoint_row_uses_science_acquisition_assertion",
          "line": 58,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_rs422_replay.py",
      "package": "tests",
      "module": "test_rs422_replay",
      "description": "Provides `test_rs422_replay` module logic.",
      "functions": [
        {
          "name": "test_rs422_replay_queues_due_packets_and_restores_live_polling",
          "line": 9,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_stopping_rs422_replay_discards_pending_packets",
          "line": 39,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_sci_identity_keeps_packets_with_same_header_from_different_log_positions",
          "line": 54,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/tests/test_simulated_fdir.py",
      "package": "tests",
      "module": "test_simulated_fdir",
      "description": "Provides `test_simulated_fdir` module logic.",
      "functions": [
        {
          "name": "fdir_actions",
          "line": 37,
          "description": "Replace UI/hardware side effects while retaining FDIR logic.",
          "kind": "function"
        },
        {
          "name": "_parameter",
          "line": 75,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_midpoint",
          "line": 79,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_warning_only_value",
          "line": 84,
          "description": "Choose an ADU outside warning limits but still inside alarm limits.",
          "kind": "function"
        },
        {
          "name": "_alarm_value",
          "line": 103,
          "description": "Choose a valid 12-bit ADU outside the alarm limits.",
          "kind": "function"
        },
        {
          "name": "_nominal_hk",
          "line": 117,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_messages",
          "line": 125,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_fdir_parameter_limits_are_sourced_from_constants",
          "line": 129,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_nominal_ob_values_do_not_latch_fdir",
          "line": 179,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_thermistor_warning_latches_once_and_prompts_once",
          "line": 197,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_thermistor_alarm_supersedes_its_latched_warning",
          "line": 218,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_separate_thermistor_alarm_still_generates_a_new_prompt",
          "line": 243,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_voltage_alarm_requests_automatic_shutdown_only_on_new_latch",
          "line": 271,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_fdir_log_format_follows_display_mode",
          "line": 297,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_reset_clears_ob_fdir_latches_and_allows_retrigger",
          "line": 320,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_warning_limit_endpoints_are_inclusive_and_remain_nominal",
          "line": 354,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_alarm_limit_endpoints_are_not_classified_as_alarm",
          "line": 378,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_disabled_ob_fdir_simulator_clears_exposed_flags_and_has_no_actions",
          "line": 396,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_missing_or_invalid_ob_adc_field_is_ignored_safely",
          "line": 421,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_left_aligned_16_bit_adc_is_normalised_before_fdir_check",
          "line": 437,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_json_like_restored_fdir_state_is_normalised_to_runtime_types",
          "line": 452,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_simultaneous_voltage_and_thermistor_alarms_prioritise_auto_shutdown",
          "line": 479,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_alarm_latch_does_not_downgrade_when_value_moves_to_warning_region",
          "line": 501,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_fdir_bitmask_matches_tmstruct_flag_ordering",
          "line": 526,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_adc12_normalisation",
          "line": 544,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_reset_updates_ob_alarm_light_controller",
          "line": 548,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_DummyLogger",
          "line": 13,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 14,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_record",
              "line": 17,
              "description": "",
              "kind": "method"
            },
            {
              "name": "debug",
              "line": 20,
              "description": "",
              "kind": "method"
            },
            {
              "name": "info",
              "line": 23,
              "description": "",
              "kind": "method"
            },
            {
              "name": "warning",
              "line": 26,
              "description": "",
              "kind": "method"
            },
            {
              "name": "error",
              "line": 29,
              "description": "",
              "kind": "method"
            },
            {
              "name": "exception",
              "line": 32,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/tests/test_tek_scope_api.py",
      "package": "tests",
      "module": "test_tek_scope_api",
      "description": "Provides `test_tek_scope_api` module logic.",
      "functions": [
        {
          "name": "test_trigger_configuration_uses_setup_source_and_enabled_channels",
          "line": 66,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trigger_configuration_rejects_non_channel_trigger_source",
          "line": 80,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_arm_single_sets_rising_edge_and_sequence_mode",
          "line": 89,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recall_setup_uses_long_completion_timeout_then_restores_default",
          "line": 104,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_recall_setup_replays_commands_from_local_tektronix_archive",
          "line": 124,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_repository_inrush_setup_is_replayed_as_a_local_tektronix_archive",
          "line": 138,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_connect_clears_stale_replies_and_queries_idn_once",
          "line": 152,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_scope_sessions_are_serialized",
          "line": 186,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trigger_level_converts_ma_to_scope_amperes",
          "line": 217,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_configure_inrush_capture_sets_ch1_scale_timebase_and_trigger_without_unit_query",
          "line": 230,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_configure_inrush_capture_requires_ch1_enabled",
          "line": 249,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode_transition_axes_set_only_the_specified_current_scale_and_timebase",
          "line": 261,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode_transition_timebase_only_preserves_recalled_vertical_scale",
          "line": 279,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mode_transition_current_scale_supports_milliamps_units",
          "line": 294,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_trigger_level_rejects_unscaled_voltage_channel",
          "line": 309,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_waveform_export_applies_scope_preamble_scaling",
          "line": 318,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "FakeInstrument",
          "line": 12,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 13,
              "description": "",
              "kind": "method"
            },
            {
              "name": "write",
              "line": 20,
              "description": "",
              "kind": "method"
            },
            {
              "name": "clear",
              "line": 23,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 26,
              "description": "",
              "kind": "method"
            },
            {
              "name": "query",
              "line": 29,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/tests/test_ui_alarm_and_checks.py",
      "package": "tests",
      "module": "test_ui_alarm_and_checks",
      "description": "Provides `test_ui_alarm_and_checks` module logic.",
      "functions": [
        {
          "name": "test_acquisition_completion_does_not_check_science_point_temperatures",
          "line": 10,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_acquisition_report_preserves_state6_failure",
          "line": 41,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_voltage_specific_consumption_bounds_use_workbook_values",
          "line": 84,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_voltage_specific_consumption_check_uses_measured_psu_output",
          "line": 98,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_unknown_or_off_voltage_uses_existing_model_consumption",
          "line": 112,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_windowed_consumption_uses_voltage_from_captured_samples",
          "line": 122,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_plot_samples_retain_real_and_adu_values_for_each_timestamp",
          "line": 146,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_ob_alarm_details_filter_only_ob_related_flags",
          "line": 219,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_eb_alarm_details_filter_only_eb_related_flags_and_tcs_rejected",
          "line": 240,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_log_new_hk_alarm_details_logs_raise_once",
          "line": 259,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_detects_non_zero_error_and_fdir_fields",
          "line": 286,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_valid_hk",
          "line": 316,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_valid_post",
          "line": 334,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_alarm_detail_helpers_handle_missing_namespaces",
          "line": 346,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_alarm_detail_is_logged_again_after_clear_and_retrigger",
          "line": 360,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_reports_missing_hk",
          "line": 372,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_accepts_valid_hk",
          "line": 378,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_failure_reports_actual_and_expected_range",
          "line": 384,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_reports_missing_required_field",
          "line": 396,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_reports_none_value_without_conversion_error",
          "line": 406,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_post_check_reports_missing_post",
          "line": 416,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_post_check_accepts_valid_crc_and_status_fields",
          "line": 422,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_post_check_reports_each_failed_status_or_crc",
          "line": 428,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_post_failure_diagnostics_are_separate_from_errors",
          "line": 449,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_post_check_reports_conversion_error",
          "line": 493,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_perform_hk_check_rejects_unknown_check_type",
          "line": 502,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_DummyLogger",
          "line": 207,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 208,
              "description": "",
              "kind": "method"
            },
            {
              "name": "warning",
              "line": 212,
              "description": "",
              "kind": "method"
            },
            {
              "name": "error",
              "line": 215,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/tests/test_ui_mms_controller.py",
      "package": "tests",
      "module": "test_ui_mms_controller",
      "description": "Provides `test_ui_mms_controller` module logic.",
      "functions": [
        {
          "name": "test_menu_invoke_passes_ob_port_to_ob_fft_script",
          "line": 24,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_reasons_masks_ob_general_error",
          "line": 40,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_standby_checks_ob_limits_only_after_ob_hk_arrives",
          "line": 65,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_faults_remain_active_before_first_ob_hk",
          "line": 99,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_reasons_adds_ob_error_details_even_without_active_bits",
          "line": 127,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_runs_actions_and_latches",
          "line": 149,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_returns_early_when_latched",
          "line": 228,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_app",
          "line": 257,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_run_mms",
          "line": 261,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_patch_direct_mms_runner",
          "line": 275,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_returns_early_when_already_in_progress",
          "line": 284,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_without_running_script_skips_abort_and_handles_missing_psu",
          "line": 296,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_safe_command_failure_still_attempts_psu_shutdown",
          "line": 314,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_ret_command_failure_still_attempts_psu_shutdown",
          "line": 335,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_safe_state_skips_ob5v_disable_pre_action",
          "line": 355,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_unconfirmed_safe_state_still_shuts_down_psu",
          "line": 380,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_psu_shutdown_exception_is_logged_but_trigger_stays_latched",
          "line": 405,
          "description": "",
          "kind": "function"
        },
        {
          "name": "test_mms_io_bound_failure_records_error_and_clears_in_progress",
          "line": 425,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "_DummyLogger",
          "line": 10,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 11,
              "description": "",
              "kind": "method"
            },
            {
              "name": "warning",
              "line": 14,
              "description": "",
              "kind": "method"
            },
            {
              "name": "info",
              "line": 17,
              "description": "",
              "kind": "method"
            },
            {
              "name": "error",
              "line": 20,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/app_theme.py",
      "package": "utility_modules",
      "module": "app_theme",
      "description": "Provides `app_theme` module logic.",
      "functions": [
        {
          "name": "_extract_block_vars",
          "line": 12,
          "description": "Return all CSS custom properties declared by *selector*.\n\nA stylesheet may contain several ``:root`` blocks for readability. All\nmatching blocks are merged in source order, so later declarations override\nearlier declarations exactly as they do in CSS.",
          "kind": "function"
        },
        {
          "name": "_resolve_vars",
          "line": 35,
          "description": "Resolve var(--x) references until all values are concrete colours.",
          "kind": "function"
        },
        {
          "name": "load_css_vars",
          "line": 52,
          "description": "Load and resolve CSS variables for the requested theme.\n\nEvery ``:root`` block is merged first. The selected\n``body.theme-dark`` or ``body.theme-light`` block is then applied over the\nroot values.\n\nReturned keys retain their CSS spelling without the leading ``--``.\nFor example, ``--plot-color-1`` becomes ``\"plot-color-1\"`` here.",
          "kind": "function"
        },
        {
          "name": "get_theme_palette",
          "line": 73,
          "description": "Map resolved CSS variables to Python-friendly palette keys.\n\nAll CSS variables are included automatically with hyphens converted to\nunderscores. Therefore ``--plot-color-1`` is available to Python as\n``palette[\"plot_color_1\"]``.\n\nA small set of compatibility aliases is also provided for plotting code\nwhose key names describe purpose rather than the exact CSS variable name.",
          "kind": "function"
        },
        {
          "name": "get_plot_colors",
          "line": 111,
          "description": "Return numbered plot colours from the mapped CSS palette.\n\nCSS variables are expected to be named ``--plot-color-1`` through\n``--plot-color-N``. Missing or blank values raise a clear error before\nMatplotlib receives an invalid ``None`` colour.",
          "kind": "function"
        },
        {
          "name": "apply_plot_theme",
          "line": 143,
          "description": "Apply the given color palette to a matplotlib Axes object.",
          "kind": "function"
        },
        {
          "name": "ui_font_size",
          "line": 230,
          "description": "Return a CSS-ready font-size string for UI use, or None.\n\n- If *raw* is None, return None (do not fallback).\n- If *raw* is an int/float, returns \"{int}px\".\n- If *raw* is a numeric string like \"14\" or \"14.0\", returns \"14px\".\n- If *raw* already looks like a CSS size (endswith \"px\", \"rem\", \"em\",\n  or contains \"clamp(\"), returns it unchanged.\n- If parsing fails, return None.",
          "kind": "function"
        },
        {
          "name": "font_size_px",
          "line": 256,
          "description": "Return a numeric font size in points for Matplotlib, or None.\n\n- If *raw* cannot be parsed or is None, return None (no fallback).\n- Converts px/rem/em to pixels then to points (pt).",
          "kind": "function"
        },
        {
          "name": "apply_theme_to_plots",
          "line": 295,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_logo_sources",
          "line": 312,
          "description": "",
          "kind": "function"
        },
        {
          "name": "apply_theme",
          "line": 320,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/background_checks.py",
      "package": "utility_modules",
      "module": "background_checks",
      "description": "Reusable, command-aware background telemetry checks.\n\nThis module intentionally contains no GUI state. Callers inject the sleep\nfunction used while polling so scripts can remain abortible and tests can run\nwithout the UI runtime.",
      "functions": [
        {
          "name": "_power_transition_transaction",
          "line": 30,
          "description": "Own the OB link from power-command ACK through a confirming HK sample.",
          "kind": "function"
        },
        {
          "name": "calculate_ob_current_profile",
          "line": 56,
          "description": "Calculate rail totals from an HK response or named expected state.",
          "kind": "function"
        },
        {
          "name": "gate_script_control",
          "line": 112,
          "description": "Honor Pause/Stop before a script action that runs outside CommandChecks.",
          "kind": "function"
        },
        {
          "name": "switch_psu",
          "line": 123,
          "description": "Switch PSU outputs, optionally limiting the switch to one channel.\n\nPSU control is serially shared with the GUI monitor path. Wait (bounded) for\nthe lock rather than silently skipping the switch, since a dropped switch\nwould leave the PSU in the wrong state. When channel is omitted, switch all\noutputs; otherwise, switch only the specified channel.",
          "kind": "function"
        },
        {
          "name": "set_psu_channel_voltage",
          "line": 159,
          "description": "Set one PSU channel voltage while serializing access with the monitor.",
          "kind": "function"
        },
        {
          "name": "request_hk",
          "line": 186,
          "description": "Request and validate that a housekeeping response was received.",
          "kind": "function"
        },
        {
          "name": "request_science",
          "line": 200,
          "description": "Request and validate SCI telemetry, optionally deferring temperature limits.",
          "kind": "function"
        },
        {
          "name": "_read_psu_snapshot_from_queue",
          "line": 219,
          "description": "Return the latest valid PSU sample from the monitor cache.\n\nThis is the EB contract: the monitor thread publishes the same sample to both\nthe plotting queue and the latest-PSU cache. Validation must not drain or\nconsume the live graph queue; it should read the latest cached sample only.",
          "kind": "function"
        },
        {
          "name": "read_psu_channels",
          "line": 243,
          "description": "Return the latest PSU telemetry sample from the queue.\n\nPSU verification paths must not touch the live serial port. The monitor thread is\nthe only component allowed to poll the hardware; validation code must consume the\nbuffered sample it publishes into ``egse_config.psu_queue``.",
          "kind": "function"
        },
        {
          "name": "log_psu_snapshot",
          "line": 259,
          "description": "Read and log PSU channels for operator review.",
          "kind": "function"
        },
        {
          "name": "log_thermal_status",
          "line": 269,
          "description": "Log the thermal response values used by the OB qualification.",
          "kind": "function"
        },
        {
          "name": "log_science_measurement",
          "line": 278,
          "description": "Log the science channels and temperatures used by the OB qualification.",
          "kind": "function"
        },
        {
          "name": "report_check",
          "line": 294,
          "description": "Report a grouped check result, optionally using injected UI notifications.",
          "kind": "function"
        },
        {
          "name": "_assert_no_errors",
          "line": 320,
          "description": "",
          "kind": "function"
        },
        {
          "name": "check_hk",
          "line": 327,
          "description": "Validate that a response is a usable, error-free HK packet.",
          "kind": "function"
        },
        {
          "name": "check_science",
          "line": 356,
          "description": "Validate a complete SCI packet, optionally deferring temperature limits.",
          "kind": "function"
        },
        {
          "name": "_check_science_temperature",
          "line": 380,
          "description": "",
          "kind": "function"
        },
        {
          "name": "check_motor_params",
          "line": 386,
          "description": "Ensure motor configuration matches the expected qualification values.",
          "kind": "function"
        },
        {
          "name": "check_ob_V_rails",
          "line": 395,
          "description": "Append an error if the HK ob Voltages are not in bounds.",
          "kind": "function"
        },
        {
          "name": "check_ob_trps",
          "line": 419,
          "description": "Append an error if the HK ob Voltages are not in bounds.",
          "kind": "function"
        },
        {
          "name": "check_thermal",
          "line": 462,
          "description": "Verify heater HK state against the last heater-control command.",
          "kind": "function"
        },
        {
          "name": "check_powered",
          "line": 479,
          "description": "Verify board enable state against the last power-control command.",
          "kind": "function"
        },
        {
          "name": "check_current_profile",
          "line": 486,
          "description": "Validate OB rail currents against a named measurement profile.\n\n``readings`` uses the PSU reader's ``{channel: (volts, amps)}`` format. The\nexpected CH1-CH3 totals are derived from the supplied hardware state; TEC\nis therefore never included. Every rail uses a flat +/-10 mA tolerance\n(``limits.PSU_CURRENT_TOLERANCE_MA``).",
          "kind": "function"
        },
        {
          "name": "check_current_profile_channel",
          "line": 534,
          "description": "Validate one rail for the active state and return its measured mA value.",
          "kind": "function"
        },
        {
          "name": "mechanism_current_adu",
          "line": 552,
          "description": "Return the mechanism-current ADC count represented by HK_MECH_CUR.\n\nHK_MECH_CUR is a fixed-point field: the ADC count is stored in the upper\n12 bits. The count is the net current reported by the monitor. When the\nmechanism or detector heaters are enabled, their combined negative\ncontribution is already included in that net reading and must not be\nsubtracted a second time. The ADC clips negative net currents at zero.",
          "kind": "function"
        },
        {
          "name": "check_mechanism_current_zero",
          "line": 567,
          "description": "Append an error if the net mechanism current is above zero plus tolerance.",
          "kind": "function"
        },
        {
          "name": "check_mechanism_idle",
          "line": 585,
          "description": "Append an error if the net mechanism current exceeds the idle threshold plus tolerance.",
          "kind": "function"
        },
        {
          "name": "check_motor_hold_current",
          "line": 603,
          "description": "Append errors when HK or PSU telemetry shows no motor holding current.",
          "kind": "function"
        },
        {
          "name": "check_motor_stopped",
          "line": 632,
          "description": "Validate that a motor command completed without errors or motion flags.",
          "kind": "function"
        },
        {
          "name": "check_thermal_response",
          "line": 640,
          "description": "Append an error unless every monitored TRP rose by at least *min_increase_adu* (12-bit ADU).",
          "kind": "function"
        },
        {
          "name": "check_science_offsets",
          "line": 662,
          "description": "Append an error when the requested science offsets were not applied.",
          "kind": "function"
        },
        {
          "name": "check_ob_state",
          "line": 671,
          "description": "Run the same complete validation for any EB-style OB state.",
          "kind": "function"
        },
        {
          "name": "_movement_peak_readings",
          "line": 719,
          "description": "Return the peak-current sample for each rail across the whole motion.",
          "kind": "function"
        },
        {
          "name": "_movement_stable_readings",
          "line": 741,
          "description": "Return per-rail median readings from the stable portion of a move.",
          "kind": "function"
        },
        {
          "name": "check_dark_science",
          "line": 757,
          "description": "Check dark temperatures, mechanism position, and SWIR/MWIR channels.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "CommandChecks",
          "line": 781,
          "description": "Issue OB commands and verify telemetry against the last command sent.",
          "bases": [],
          "methods": [
            {
              "name": "_repeat",
              "line": 807,
              "description": "Issue a command through cmd_repeat, serialized against self.port_lock.",
              "kind": "method"
            },
            {
              "name": "hk",
              "line": 817,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_validate_hk",
              "line": 845,
              "description": "Validate an HK response already obtained by an owned transaction.",
              "kind": "method"
            },
            {
              "name": "heater",
              "line": 873,
              "description": "",
              "kind": "method"
            },
            {
              "name": "power",
              "line": 880,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_nominal_motor_params",
              "line": 900,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_motor_current",
              "line": 905,
              "description": "Set and verify a motor-current setting while retaining nominal parameters.",
              "kind": "method"
            },
            {
              "name": "set_motor_speed",
              "line": 918,
              "description": "Set and verify a motor-speed setting while retaining other parameters.",
              "kind": "method"
            },
            {
              "name": "current",
              "line": 931,
              "description": "Run the named OB-only current check.",
              "kind": "method"
            },
            {
              "name": "state",
              "line": 947,
              "description": "Validate HK state and OB rail currents through one uniform API.",
              "kind": "method"
            },
            {
              "name": "move",
              "line": 968,
              "description": "",
              "kind": "method"
            },
            {
              "name": "move_to_absolute_position",
              "line": 1037,
              "description": "Move to an absolute motor position and verify the final position.",
              "kind": "method"
            },
            {
              "name": "home",
              "line": 1069,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_movement_distance_mm",
              "line": 1139,
              "description": "Convert absolute motor steps into travelled distance in mm.",
              "kind": "method"
            },
            {
              "name": "_movement_speed_mm_s",
              "line": 1144,
              "description": "Compute movement speed in mm/s from step count and elapsed time.",
              "kind": "method"
            },
            {
              "name": "_assert_elapsed_within_tolerance",
              "line": 1152,
              "description": "Check elapsed time against a nominal duration with a symmetric tolerance.",
              "kind": "method"
            },
            {
              "name": "_raise_if_aborted",
              "line": 1169,
              "description": "Raise the script abort exception when the UI requests a stop.",
              "kind": "method"
            },
            {
              "name": "_wait_if_paused",
              "line": 1179,
              "description": "Block before issuing the next OB command while the UI pause is active.",
              "kind": "method"
            },
            {
              "name": "_wait_for_stop",
              "line": 1187,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_check_stopped",
              "line": 1279,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/comms.py",
      "package": "utility_modules",
      "module": "comms",
      "description": "Provides `comms` module logic.",
      "functions": [
        {
          "name": "initialise_comms",
          "line": 13,
          "description": "Initialise an unopened RS485 port with project communication settings.",
          "kind": "function"
        },
        {
          "name": "open_comms",
          "line": 39,
          "description": "Open an initialised RS485 port and clear stale input/output buffers.",
          "kind": "function"
        },
        {
          "name": "close_comms",
          "line": 53,
          "description": "Clear buffers and close an open RS485 port.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/crc8_function.py",
      "package": "utility_modules",
      "module": "crc8_function",
      "description": "Provides `crc8_function` module logic.",
      "functions": [
        {
          "name": "crc8Calculate",
          "line": 6,
          "description": "Append CRC8 to a hex command string and return bytes ready to send.",
          "kind": "function"
        },
        {
          "name": "crc8InjectErr",
          "line": 16,
          "description": "Append an invalid trailing byte to inject a deliberate CRC mismatch.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/cyclic_hk.py",
      "package": "utility_modules",
      "module": "cyclic_hk",
      "description": "Independent, non-overlapping scheduler for cyclic OB housekeeping requests.",
      "functions": [],
      "classes": [
        {
          "name": "CyclicHKController",
          "line": 12,
          "description": "Schedule HK transactions without ever writing to the OB port directly.\n\n``submit_hk`` must enqueue a complete HK command/response transaction on\nthe shared OB serial worker.  Only one cyclic transaction may be queued or\nrunning at a time, preventing a slow link from creating an HK backlog.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 20,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_validate_interval",
              "line": 43,
              "description": "",
              "kind": "method"
            },
            {
              "name": "enabled",
              "line": 50,
              "description": "",
              "kind": "method"
            },
            {
              "name": "interval_s",
              "line": 55,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_enabled",
              "line": 59,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_interval",
              "line": 67,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 75,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_clear_pending",
              "line": 84,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_run",
              "line": 96,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/desktop_launcher.py",
      "package": "utility_modules",
      "module": "desktop_launcher",
      "description": "Desktop application wrapper using pywebview.\nRuns the NiceGUI app as a standalone desktop application.",
      "functions": [
        {
          "name": "register_desktop_window",
          "line": 18,
          "description": "Register the active pywebview window for shutdown callbacks.",
          "kind": "function"
        },
        {
          "name": "destroy_desktop_window",
          "line": 23,
          "description": "Destroy the pywebview window if running in desktop mode.",
          "kind": "function"
        },
        {
          "name": "run_app_in_desktop",
          "line": 32,
          "description": "Run the NiceGUI app in a pywebview desktop window.\n\nArgs:\n    reload: Enable hot reload (for development) - Note: reload doesn't work with\n            threaded pywebview due to signal handling requirements in main thread.\n            Use browser-based launcher (src/main.py) for development with reload.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/ebtcs.py",
      "package": "utility_modules",
      "module": "ebtcs",
      "description": "Provides `ebtcs` module logic.",
      "functions": [
        {
          "name": "_resolve_tc_name",
          "line": 46,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_build_ebtc_line",
          "line": 53,
          "description": "",
          "kind": "function"
        },
        {
          "name": "update_tc_t",
          "line": 66,
          "description": "Update the sleep time after sending a TC command, allowing dynamic adjustment based on expected response times.",
          "kind": "function"
        },
        {
          "name": "send_tc",
          "line": 72,
          "description": "Method to send an EB TC command to CmdTool and write command log.",
          "kind": "function"
        },
        {
          "name": "configure_send_flow_control",
          "line": 98,
          "description": "Configure pause/abort hooks only for commands sent by the calling thread.",
          "kind": "function"
        },
        {
          "name": "clear_send_flow_control",
          "line": 105,
          "description": "Disable flow-control hooks for the calling thread.",
          "kind": "function"
        },
        {
          "name": "_gate_send",
          "line": 110,
          "description": "Block or reject sends based on configured pause/abort hooks.",
          "kind": "function"
        },
        {
          "name": "verify_ack_hdr",
          "line": 128,
          "description": "Verify basic TC acknowledgement fields from HK snapshots.",
          "kind": "function"
        },
        {
          "name": "verify_blank_ack_params",
          "line": 154,
          "description": "Verify optional fields are zero, mirroring tc.py blank ACK checks.",
          "kind": "function"
        },
        {
          "name": "_verify_field_equals",
          "line": 168,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_flag_equals",
          "line": 182,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_read_latest_hk_and_index",
          "line": 200,
          "description": "Read latest HK and its line index from currently selected RS422 log.",
          "kind": "function"
        },
        {
          "name": "_wait_for_response_hk",
          "line": 215,
          "description": "Wait for a newer HK packet after command send.",
          "kind": "function"
        },
        {
          "name": "_verify_tc",
          "line": 229,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_verify_tc_applied",
          "line": 250,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_send_named_tc",
          "line": 277,
          "description": "",
          "kind": "function"
        },
        {
          "name": "ret",
          "line": 297,
          "description": "",
          "kind": "function"
        },
        {
          "name": "hk_request",
          "line": 307,
          "description": "",
          "kind": "function"
        },
        {
          "name": "patch",
          "line": 311,
          "description": "",
          "kind": "function"
        },
        {
          "name": "dump",
          "line": 315,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_hk_rate",
          "line": 319,
          "description": "",
          "kind": "function"
        },
        {
          "name": "monitor_addr",
          "line": 323,
          "description": "",
          "kind": "function"
        },
        {
          "name": "abort",
          "line": 327,
          "description": "",
          "kind": "function"
        },
        {
          "name": "generic_tc",
          "line": 331,
          "description": "",
          "kind": "function"
        },
        {
          "name": "safe",
          "line": 335,
          "description": "",
          "kind": "function"
        },
        {
          "name": "standby",
          "line": 343,
          "description": "",
          "kind": "function"
        },
        {
          "name": "acquisition",
          "line": 350,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_motor_configs",
          "line": 354,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_heater_configs",
          "line": 358,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_acq_configs",
          "line": 362,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_tec_setpoint",
          "line": 366,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_fdir",
          "line": 370,
          "description": "",
          "kind": "function"
        },
        {
          "name": "en_mech_board",
          "line": 374,
          "description": "",
          "kind": "function"
        },
        {
          "name": "en_det_board",
          "line": 378,
          "description": "",
          "kind": "function"
        },
        {
          "name": "en_mech_heater",
          "line": 382,
          "description": "",
          "kind": "function"
        },
        {
          "name": "en_det_heater",
          "line": 386,
          "description": "",
          "kind": "function"
        },
        {
          "name": "en_ob5v",
          "line": 390,
          "description": "",
          "kind": "function"
        },
        {
          "name": "ob_park",
          "line": 394,
          "description": "",
          "kind": "function"
        },
        {
          "name": "ob_homing",
          "line": 398,
          "description": "",
          "kind": "function"
        },
        {
          "name": "ob_hk",
          "line": 402,
          "description": "",
          "kind": "function"
        },
        {
          "name": "check_memory",
          "line": 406,
          "description": "",
          "kind": "function"
        },
        {
          "name": "goto",
          "line": 410,
          "description": "",
          "kind": "function"
        },
        {
          "name": "copy_memory",
          "line": 414,
          "description": "",
          "kind": "function"
        },
        {
          "name": "switch_rs422",
          "line": 418,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_tec_current",
          "line": 422,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/eb_interface.py",
      "package": "utility_modules",
      "module": "eb_interface",
      "description": "Provides `eb_interface` module logic.",
      "functions": [
        {
          "name": "_copy_session_logs_from_dir",
          "line": 369,
          "description": "Copy logs created/updated during current EGSE session from src_dir to dst_dir.",
          "kind": "function"
        },
        {
          "name": "sync_egse_session_logs",
          "line": 402,
          "description": "Copy EB external logs (CmdTool and RS422) into this app session log folder.",
          "kind": "function"
        },
        {
          "name": "sync_egse_session_logs_with_retry",
          "line": 432,
          "description": "Retry log sync briefly to catch files created shortly after stop command returns.",
          "kind": "function"
        },
        {
          "name": "reset_rs422_log_changed_state",
          "line": 456,
          "description": "Force the next RS422 poll to refresh the selected log.",
          "kind": "function"
        },
        {
          "name": "rs422_log_changed",
          "line": 462,
          "description": "Return True if the RS422 log path or mtime changed since last check.",
          "kind": "function"
        },
        {
          "name": "get_egse_log_snapshot",
          "line": 482,
          "description": "Return latest EB EGSE log snapshot if changed.\nReturns (changed, header, lines, error).",
          "kind": "function"
        },
        {
          "name": "get_egse_interface",
          "line": 521,
          "description": "Get the EGSE interface instance, initializing it if it doesn't exist.",
          "kind": "function"
        },
        {
          "name": "update_egse_interface_path",
          "line": 529,
          "description": "Update the single EGSE interface path used by all EGSE operations.",
          "kind": "function"
        },
        {
          "name": "select_cmd_script",
          "line": 539,
          "description": "Open a file picker instance to select an EGSE script file and send it to CmdTool using Typecast.",
          "kind": "function"
        },
        {
          "name": "select_egse_folder",
          "line": 573,
          "description": "Open folder picker to set the EGSE tools directory.",
          "kind": "function"
        },
        {
          "name": "select_rs422_log",
          "line": 594,
          "description": "Open file picker to select an RS422if log file.",
          "kind": "function"
        },
        {
          "name": "locate_latest_egse_log",
          "line": 621,
          "description": "Locate the newest EB EGSE log file.",
          "kind": "function"
        },
        {
          "name": "start_egse_tools",
          "line": 631,
          "description": "Method that runs the batch file to start the EGSE tools.",
          "kind": "function"
        },
        {
          "name": "stop_egse_tools",
          "line": 669,
          "description": "Stop the EGSE tools.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "EGSEInterface",
          "line": 33,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 34,
              "description": "Interface class to manage interactions with the EB EGSE tools, including starting/stopping the tools and sending commands via typecasting.",
              "kind": "method"
            },
            {
              "name": "_set_clipboard_text",
              "line": 40,
              "description": "Set Windows clipboard text using CF_UNICODETEXT.",
              "kind": "method"
            },
            {
              "name": "_focus_cmdtool_entry",
              "line": 86,
              "description": "Focus likely Tkinter command entry by clicking near bottom-left input area.",
              "kind": "method"
            },
            {
              "name": "start_egse",
              "line": 109,
              "description": "Start the EGSE tools by running the Start_tools.bat script. Optionally, a script argument can be passed to be executed after the tools start.",
              "kind": "method"
            },
            {
              "name": "stop_egse",
              "line": 138,
              "description": "Stop the EGSE tools by running the Stop_tools.bat script.",
              "kind": "method"
            },
            {
              "name": "typecast",
              "line": 158,
              "description": "Send the script file path to CmdTool as @filepath, not line by line.",
              "kind": "method"
            },
            {
              "name": "send_command_to_cmdtool",
              "line": 187,
              "description": "Send a single command string to the CmdTool input window.",
              "kind": "method"
            },
            {
              "name": "_connect_cmdtool_window",
              "line": 222,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_resolve_cmdtool_input",
              "line": 247,
              "description": "Resolve the text input control in CmdTool for direct command send.",
              "kind": "method"
            },
            {
              "name": "_send_text_to_cmdtool_input",
              "line": 266,
              "description": "Send text to CmdTool using clipboard + paste (Tkinter-compatible approach).\n\nCmdTool is built with Tkinter and doesn't have standard Windows Edit controls.\nClipboard paste is the most reliable method for Tkinter apps.\nFalls back to keyboard typing if clipboard fails.",
              "kind": "method"
            },
            {
              "name": "send_makesafe",
              "line": 316,
              "description": "Send MakeSafe sequence into CmdTool and verify SAFE operating state.\n\nSequence:\n1) ENFYS_SAFE 0\n2) wait 2000 ms\n3) ENFYS_RET 0 0 0 0 0 0",
              "kind": "method"
            },
            {
              "name": "wait_for_safe_state",
              "line": 335,
              "description": "Poll latest HK from RS422 log until CURRENT_OPERATING_STATE becomes SAFE (0x02).",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/eb_packet_utility.py",
      "package": "utility_modules",
      "module": "eb_packet_utility",
      "description": "Provides `eb_packet_utility` module logic.",
      "functions": [
        {
          "name": "_note_sci_packet",
          "line": 66,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_sci_received_count",
          "line": 80,
          "description": "Return the number of distinct EB science packets decoded from the RS422 log.",
          "kind": "function"
        },
        {
          "name": "get_sci_packets_since",
          "line": 86,
          "description": "Return decoded headers of EB science packets received after *received_count*.",
          "kind": "function"
        },
        {
          "name": "get_hk_sequence",
          "line": 93,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_psu_sequence",
          "line": 98,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_post_sequence",
          "line": 103,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_latest_post",
          "line": 108,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_latest_hk_age_s",
          "line": 113,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_latest_psu_age_s",
          "line": 120,
          "description": "",
          "kind": "function"
        },
        {
          "name": "wait_for_fresh_hk",
          "line": 127,
          "description": "Wait for HK newer than *after_sequence* (or newer than this call).\n\nSequence tracking avoids the old Event.clear()/wait() race where a packet\narriving just before verification could be discarded as though it never\narrived.",
          "kind": "function"
        },
        {
          "name": "wait_for_fresh_post",
          "line": 147,
          "description": "Wait for POST newer than *after_sequence* (or newer than this call).",
          "kind": "function"
        },
        {
          "name": "set_latest_hk",
          "line": 162,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_latest_post",
          "line": 175,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_latest_hk",
          "line": 187,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_latest_psu",
          "line": 192,
          "description": "Publish the latest PSU sample without consuming the GUI plotting queue.",
          "kind": "function"
        },
        {
          "name": "get_latest_psu",
          "line": 204,
          "description": "",
          "kind": "function"
        },
        {
          "name": "wait_for_fresh_psu",
          "line": 209,
          "description": "Wait for a PSU sample newer than *after_sequence* without using the GUI queue.",
          "kind": "function"
        },
        {
          "name": "get_smoothed_latest_psu",
          "line": 224,
          "description": "Return an MA-smoothed copy of the latest cached PSU telemetry.\n\nCurrent fields are averaged across the newest cached samples while status,\nvoltage and timestamp fields come from the newest sample.",
          "kind": "function"
        },
        {
          "name": "_read_rs422_lines",
          "line": 269,
          "description": "Read RS422 text, using only a bounded tail for latest-only polling.",
          "kind": "function"
        },
        {
          "name": "read_rs422_replay",
          "line": 303,
          "description": "Decode timestamped EB telemetry packets for replay through the GUI.",
          "kind": "function"
        },
        {
          "name": "read_pkt",
          "line": 362,
          "description": "Reads packet from EB RS422_if.log files.",
          "kind": "function"
        },
        {
          "name": "read_block_length",
          "line": 486,
          "description": "Read the block length from bytes 12-13 of the packet data. Returns None if packet is too short.",
          "kind": "function"
        },
        {
          "name": "trim_sci_packet_by_block_length",
          "line": 493,
          "description": "Trims Science packet to header + block length if block length is present and packet is long enough. Otherwise returns original packet data.",
          "kind": "function"
        },
        {
          "name": "parse_eb_hk",
          "line": 511,
          "description": "Parse EB Housekeeping packet data and decode all relevant fields, using the defined dictionaries from TMStruct",
          "kind": "function"
        },
        {
          "name": "decode_post_hk",
          "line": 673,
          "description": "",
          "kind": "function"
        },
        {
          "name": "decode_dump_data",
          "line": 688,
          "description": "Decodes Dump Data SCI packet using the defined dictionary from TMStruct for dump_data",
          "kind": "function"
        },
        {
          "name": "decode_cscience_data",
          "line": 704,
          "description": "Decodes Critical Science Data SCI packet using the defined dictionary from TMStruct for eb_sci_header, and trims packet to header + block length if block length is present.",
          "kind": "function"
        },
        {
          "name": "decode_ncscience_data",
          "line": 723,
          "description": "Decodes Non-Critical Science Data SCI packet using the defined dictionary from TMStruct for eb_sci_header, and trims packet to header + block length if block length is present.",
          "kind": "function"
        },
        {
          "name": "decode_sci_data_points",
          "line": 743,
          "description": "Decodes SCI data points from a decoded SCI packet, returning a list of SimpleNamespace objects.",
          "kind": "function"
        },
        {
          "name": "merge_sci_data_packet",
          "line": 804,
          "description": "Decodes SCI data points from a decoded SCI packet, and merges decoded SCI data point fields with base packet fields.",
          "kind": "function"
        },
        {
          "name": "adu_to_temp",
          "line": 840,
          "description": "",
          "kind": "function"
        },
        {
          "name": "resistance_to_temp",
          "line": 847,
          "description": "Convert thermistor resistance in ohms to degrees Celsius.",
          "kind": "function"
        },
        {
          "name": "eb_tec_adu_to_temp",
          "line": 853,
          "description": "Convert the EB TEC thermistor ADC DN to degrees Celsius.",
          "kind": "function"
        },
        {
          "name": "decode_eb_trps",
          "line": 868,
          "description": "Convert a thermistor ADU value to temperature in Celsius using the B-parameter equation.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "RS422ReplayRecord",
          "line": 59,
          "description": "",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/utility_modules/egse_logger.py",
      "package": "utility_modules",
      "module": "egse_logger",
      "description": "Provides `egse_logger` module logic.",
      "functions": [
        {
          "name": "get_loggers",
          "line": 8,
          "description": "Initializes and returns the event_log, info_log, and psu_log loggers.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/hk_conversions.py",
      "package": "utility_modules",
      "module": "hk_conversions",
      "description": "Universal ADU-to-physical conversion table for EB/OB HK telemetry fields.\n\nAdd an entry here whenever a new field needs a physical conversion.  Both the\nmetrics card system and plot card system consume this table so the scaling\nlogic lives in exactly one place.\n\nUsage\n-----\n    from utility_modules import hk_conversions\n\n    temp = hk_conversions.decode_field(hk_packet, \"OB_DIGITAL_TRP\")  # float | None",
      "functions": [
        {
          "name": "sci_temperature_to_c",
          "line": 35,
          "description": "Convert a raw SCI temperature field to degrees Celsius.",
          "kind": "function"
        },
        {
          "name": "decode_field",
          "line": 88,
          "description": "Convert one raw HK field to its physical value.\n\nReturns None when:\n- the field is not in the conversion table\n- the packet attribute is absent / None\n- the conversion raises (e.g. ADU out of range)",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "FieldConversion",
          "line": 45,
          "description": "Conversion definition for a single HK telemetry field.",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/utility_modules/ob_log_replay.py",
      "package": "utility_modules",
      "module": "ob_log_replay",
      "description": "Hardware-free OB command/response replay using an existing run folder.",
      "functions": [
        {
          "name": "_records",
          "line": 37,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "ReplayError",
          "line": 21,
          "description": "The recording cannot satisfy a requested transaction.",
          "bases": [
            "RuntimeError"
          ],
          "methods": []
        },
        {
          "name": "Record",
          "line": 26,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "Transaction",
          "line": 32,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "OBLogReplay",
          "line": 58,
          "description": "Share a recorded timeline between virtual OB and PSU ports.\n\nNon-HK commands must match exactly. Polling reads recorded snapshots, so a\ndifferent GUI polling cadence does not consume script command responses.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 65,
              "description": "",
              "kind": "method"
            },
            {
              "name": "load",
              "line": 72,
              "description": "",
              "kind": "method"
            },
            {
              "name": "timestamp",
              "line": 142,
              "description": "",
              "kind": "method"
            },
            {
              "name": "progress",
              "line": 153,
              "description": "",
              "kind": "method"
            },
            {
              "name": "model_name",
              "line": 158,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_fail",
              "line": 164,
              "description": "",
              "kind": "method"
            },
            {
              "name": "transact",
              "line": 169,
              "description": "",
              "kind": "method"
            },
            {
              "name": "psu_value",
              "line": 196,
              "description": "",
              "kind": "method"
            },
            {
              "name": "switch_outputs",
              "line": 210,
              "description": "",
              "kind": "method"
            },
            {
              "name": "publish_psu",
              "line": 217,
              "description": "Publish recorded measurements through the normal PSU cache/GUI queue.",
              "kind": "method"
            },
            {
              "name": "monitor_psu",
              "line": 236,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "ReplayOBPort",
          "line": 242,
          "description": "Minimal serial endpoint used by existing OB TC/TM functions.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 245,
              "description": "",
              "kind": "method"
            },
            {
              "name": "write",
              "line": 251,
              "description": "",
              "kind": "method"
            },
            {
              "name": "read",
              "line": 257,
              "description": "",
              "kind": "method"
            },
            {
              "name": "reset_input_buffer",
              "line": 261,
              "description": "",
              "kind": "method"
            },
            {
              "name": "reset_output_buffer",
              "line": 264,
              "description": "",
              "kind": "method"
            },
            {
              "name": "flush",
              "line": 267,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 270,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "ReplayPSUPort",
          "line": 274,
          "description": "Read recorded PSU values; control writes never reach physical hardware.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 277,
              "description": "",
              "kind": "method"
            },
            {
              "name": "write",
              "line": 283,
              "description": "",
              "kind": "method"
            },
            {
              "name": "readline",
              "line": 300,
              "description": "",
              "kind": "method"
            },
            {
              "name": "reset_input_buffer",
              "line": 304,
              "description": "",
              "kind": "method"
            },
            {
              "name": "reset_output_buffer",
              "line": 307,
              "description": "",
              "kind": "method"
            },
            {
              "name": "flush",
              "line": 310,
              "description": "",
              "kind": "method"
            },
            {
              "name": "open",
              "line": 313,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 316,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/ob_serial_worker.py",
      "package": "utility_modules",
      "module": "ob_serial_worker",
      "description": "Single-owner transaction queue for the OB RS-485 port.",
      "functions": [],
      "classes": [
        {
          "name": "OBSerialWorker",
          "line": 12,
          "description": "Own one OB port and execute complete command/response transactions.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 15,
              "description": "",
              "kind": "method"
            },
            {
              "name": "submit",
              "line": 27,
              "description": "Queue a transaction and return immediately.",
              "kind": "method"
            },
            {
              "name": "call",
              "line": 36,
              "description": "Queue a transaction and wait from a non-GUI caller.",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 40,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_run",
              "line": 44,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/utility_modules/port_selection.py",
      "package": "utility_modules",
      "module": "port_selection",
      "description": "Provides `port_selection` module logic.",
      "functions": [
        {
          "name": "com_port_name",
          "line": 1,
          "description": "",
          "kind": "function"
        },
        {
          "name": "validate_com_port_selection",
          "line": 5,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/psu.py",
      "package": "utility_modules",
      "module": "psu",
      "description": "Provides `psu` module logic.",
      "functions": [
        {
          "name": "_mark_transient_toggle",
          "line": 21,
          "description": "Mark that a user-issued channel toggle occurred so monitor can reset transient timing explicitly.",
          "kind": "function"
        },
        {
          "name": "set_psu_command_in_flight",
          "line": 27,
          "description": "Mark UI command activity so monitor polling can yield and keep toggle latency low.",
          "kind": "function"
        },
        {
          "name": "_queue_shutdown_snapshot",
          "line": 33,
          "description": "Publish immediate all-off status so UI toggles reflect protection shutdown without waiting for next poll.",
          "kind": "function"
        },
        {
          "name": "init_psu_comms",
          "line": 68,
          "description": "Initialise an unopened PSU serial port handle.",
          "kind": "function"
        },
        {
          "name": "open_psu_comms",
          "line": 79,
          "description": "Open PSU serial comms and verify the expected IDN response.",
          "kind": "function"
        },
        {
          "name": "close_psu_comms",
          "line": 105,
          "description": "Return PSU to local mode, flush OS buffers, and safely close the serial port.",
          "kind": "function"
        },
        {
          "name": "psuRead",
          "line": 126,
          "description": "Read a PSU value for a channel and command type.",
          "kind": "function"
        },
        {
          "name": "parse_psu_reading",
          "line": 140,
          "description": "Parse raw PSU text readings into float values with safe fallback to 0.0.",
          "kind": "function"
        },
        {
          "name": "_oob_bounds",
          "line": 153,
          "description": "Return (lower, upper) OOB voltage bounds centred on the selected set voltage.\n\nThe tolerance window is derived from the NOM-based envelope in BUS_VOLTAGES:\n    tol_low  = NOM - MIN\n    tol_high = MAX - NOM\nand is then shifted to be centred on the currently set voltage (MIN/NOM/MAX),\nso OOB detection stays proportionally tight regardless of which mode is active.",
          "kind": "function"
        },
        {
          "name": "parse_psu_status",
          "line": 171,
          "description": "Parse PSU ON/OFF status text into int with safe fallback to 0.",
          "kind": "function"
        },
        {
          "name": "psu_monitor_thread",
          "line": 186,
          "description": "Monitor PSU channels, log telemetry, and shut down on limit violations.",
          "kind": "function"
        },
        {
          "name": "setChannels",
          "line": 508,
          "description": "Configure PSU channel voltage/current/OVP limits for OB or EB mode.",
          "kind": "function"
        },
        {
          "name": "switch_psu_channel",
          "line": 593,
          "description": "Switch a PSU channel on or off.",
          "kind": "function"
        },
        {
          "name": "switch_all_psu_channels",
          "line": 612,
          "description": "Switch all PSU channels on or off.",
          "kind": "function"
        },
        {
          "name": "apply_voltage_mode",
          "line": 620,
          "description": "Apply voltage settings based on MIN/NOM/MAX mode selection.",
          "kind": "function"
        },
        {
          "name": "shutdown_psu_outputs",
          "line": 663,
          "description": "Cut all PSU outputs and return to local mode, but keep the serial port open.\n\nUse this for protection trips (OOB / MMS) where the operator may want to\nrecover without reconnecting.  Call emergencyShutDown (or close_psu_comms)\nonly when the EGSE itself is closing.",
          "kind": "function"
        },
        {
          "name": "emergencyShutDown",
          "line": 681,
          "description": "Safely halts the background telemetry monitoring, clears channels, and releases local control.",
          "kind": "function"
        },
        {
          "name": "reconnect_psu",
          "line": 717,
          "description": "Reopen a previously closed PSU serial port and reconfigure channels.\n\nReturns True on success, False if the port could not be reopened.\nDoes not perform an IDN check \u2014 the PSU is assumed to be the same device.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/psu_log_utility.py",
      "package": "utility_modules",
      "module": "psu_log_utility",
      "description": "Provides `psu_log_utility` module logic.",
      "functions": [
        {
          "name": "load_psu_channel_samples",
          "line": 10,
          "description": "Parse PSU log file and return generic per-channel samples.\n\nEach returned record uses:\n{\n  \"TIME\": datetime,\n  \"STATUS\": bool,\n  \"CHANNELS\": {\n    \"CH1\": {\"V\": float | None, \"I\": float | None},\n    \"CH2\": {\"V\": float | None, \"I\": float | None},\n    \"CH3\": {\"V\": float | None, \"I\": float | None},\n    \"CH4\": {\"V\": float | None, \"I\": float | None},\n  }\n}\n\nExpected line format:\n- \"YYYY-mm-dd HH:MM:SS,mmm - CH3_V 28V CH3_I 0.05 CH4_V 28V CH4_I 0.5\"\n\nChannels may be partially present on each line, depending on which outputs\nwere enabled at the time.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/send_cmd.py",
      "package": "utility_modules",
      "module": "send_cmd",
      "description": "Provides `send_cmd` module logic.",
      "functions": [
        {
          "name": "cmd_repeat",
          "line": 19,
          "description": "Retry a TC once after clearing errors when the first attempt fails.",
          "kind": "function"
        },
        {
          "name": "poll_hk",
          "line": 45,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/tc.py",
      "package": "utility_modules",
      "module": "tc",
      "description": "Provides `tc` module logic.",
      "functions": [
        {
          "name": "send_tc",
          "line": 29,
          "description": "Method to send a TC command to the EGSE. This method also logs the command to a file with a timestamp.",
          "kind": "function"
        },
        {
          "name": "verify_ack_hdr",
          "line": 38,
          "description": "This function verifies the header parameters in the ACK response. If any of the parameters do not match the expected values, then a error condition is raised.",
          "kind": "function"
        },
        {
          "name": "verify_blank_ack_params",
          "line": 53,
          "description": "This function verifies that all unused parameters in the ACK response are set to 0. Saves\nhaving to check them all individually in each command. If the value is not 0, then a\ninfo_log.error is raised.\n\nArgs:\n    parsed (tm.ACK): The parsed ACK response object that already has the parameters decoded.\n    start_index (int, optional): The number of the first blank parameter, this is used to\n    generate the set of parameters that will be looped through. Defaults to 1.",
          "kind": "function"
        },
        {
          "name": "hk_request",
          "line": 78,
          "description": "Method to request HK - No parameters",
          "kind": "function"
        },
        {
          "name": "clear_errors",
          "line": 104,
          "description": "Method to Clear Errors - No parameters",
          "kind": "function"
        },
        {
          "name": "set_errors",
          "line": 138,
          "description": "Method to Set Errors - Setting : TMO|IPA|CD|AB|ABS|DSE Ignoring :IG_B|IG_O  Masking : M_CD|M_AB|M_ABS|M_DSE",
          "kind": "function"
        },
        {
          "name": "power_control",
          "line": 177,
          "description": "Method to send Power Control command. 0 - All OFF|1 - Mech ON|2 - Detec ON|3 - Both ON",
          "kind": "function"
        },
        {
          "name": "heater_control",
          "line": 216,
          "description": "Method to send Heater Control command. 16 : HTR_SCI_TOG | 8 : HTR_DETEC_MAN | 4 : HTR_DETEC_AUTO | 2 : HTR_MECH_MAN | 1 : HTR_MECH_AUTO",
          "kind": "function"
        },
        {
          "name": "set_mech_sp",
          "line": 262,
          "description": "Method to set Mechanism Thermal SetPoints. OFF_SP [0:FFF] | ON_SP [0:FFF]",
          "kind": "function"
        },
        {
          "name": "set_detec_sp",
          "line": 317,
          "description": "Method to set Detector Thermal SetPoints. OFF_SP [0:FFF] | ON_SP [0:FFF]",
          "kind": "function"
        },
        {
          "name": "set_mtr_param",
          "line": 372,
          "description": "Method to set Motor Parameters. PEAK_CURRENT [0:7F] Nom:40(85mA) | GUARD [0:FF] Nom: | RECVAL [0:FF] | SPEED [0:0F]",
          "kind": "function"
        },
        {
          "name": "mtr_mov_pos",
          "line": 436,
          "description": "Method to send Move Pos Steps command. POS_STEPS [0:10000]",
          "kind": "function"
        },
        {
          "name": "mtr_mov_neg",
          "line": 476,
          "description": "Method to send Move Neg Steps command. NEG_STEPS [0:10000]",
          "kind": "function"
        },
        {
          "name": "mtr_homing",
          "line": 516,
          "description": "\"Method to send Motor Homing command. 2 - CAL | 1 - DRIVE TO OUTER",
          "kind": "function"
        },
        {
          "name": "mtr_halt",
          "line": 554,
          "description": "Method to send Motor Halt command.No Parameters",
          "kind": "function"
        },
        {
          "name": "set_hk_samples",
          "line": 587,
          "description": "Method to send Set HK Samples command. SAMPLES [0:6]",
          "kind": "function"
        },
        {
          "name": "sci_offset",
          "line": 624,
          "description": "Method to send Set Sci Offset command. SWIR_OFFSET [0:FFF] | MWIR_OFFSET [0:FFF]",
          "kind": "function"
        },
        {
          "name": "sci_request",
          "line": 673,
          "description": "Method to send SCI Request command. SCI_ADC_SAMP [0:10] | SCI_ADC_SKIP [0:255]",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/utility_modules/tm.py",
      "package": "utility_modules",
      "module": "tm",
      "description": "Provides `tm` module logic.",
      "functions": [
        {
          "name": "get_response",
          "line": 292,
          "description": "Read the raw bytes from the serial port and return them",
          "kind": "function"
        },
        {
          "name": "parse_tm",
          "line": 299,
          "description": "Parse the raw bytes from the TM response and return the appropriate object based on the CMD ID",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "Response",
          "line": 31,
          "description": "Class Definition for the raw response received from the serial port.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 34,
              "description": "",
              "kind": "method"
            },
            {
              "name": "get_cmd_mod_id",
              "line": 41,
              "description": "Extract the command and module IDs from the raw bytes.",
              "kind": "method"
            },
            {
              "name": "verify_cmd_id",
              "line": 46,
              "description": "Verify that the command ID matches one of the expected values and set the command type accordingly.",
              "kind": "method"
            },
            {
              "name": "verify_model_id",
              "line": 54,
              "description": "Verify that the model ID matches the expected value.",
              "kind": "method"
            },
            {
              "name": "verify_crc",
              "line": 59,
              "description": "Calculate the CRC8 of the raw bytes and compare it to the expected value. The CRC8 should be 0x00 if the data is correct.",
              "kind": "method"
            }
          ]
        },
        {
          "name": "TM",
          "line": 68,
          "description": "Parent Class Definition for all TM responses. Reads the raw bytes from the response and parses them based on the dictionary defined in tmstruct.py",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 72,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_len",
              "line": 79,
              "description": "",
              "kind": "method"
            },
            {
              "name": "decode_bytes",
              "line": 82,
              "description": "Read the raw bytes and decode them into the appropriate variables using the dictionary defined in tmstruct.py",
              "kind": "method"
            },
            {
              "name": "__getattr__",
              "line": 93,
              "description": "",
              "kind": "method"
            },
            {
              "name": "decode_error_byte",
              "line": 99,
              "description": "",
              "kind": "method"
            },
            {
              "name": "decode_mtr_error_byte",
              "line": 108,
              "description": "",
              "kind": "method"
            },
            {
              "name": "decode_thrm_status_byte",
              "line": 116,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_errors",
              "line": 124,
              "description": "Check the error byte and log any errors that are asserted",
              "kind": "method"
            },
            {
              "name": "__repr__",
              "line": 145,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "HK",
          "line": 150,
          "description": "HK Class Definition. Reads the HK response and parses it based on the dictionary defined in tmstruct.py",
          "bases": [
            "TM"
          ],
          "methods": [
            {
              "name": "__init__",
              "line": 153,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_len",
              "line": 197,
              "description": "Check the length of the HK message",
              "kind": "method"
            },
            {
              "name": "check_unused",
              "line": 203,
              "description": "Check the unused bytes in the HK message. These should always be 0.",
              "kind": "method"
            }
          ]
        },
        {
          "name": "ACK",
          "line": 209,
          "description": "ACK Class Definition.",
          "bases": [
            "TM"
          ],
          "methods": [
            {
              "name": "__init__",
              "line": 212,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_len",
              "line": 229,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "SCI",
          "line": 245,
          "description": "SCI Class Definition. Reads the SCI response and parses it based on the dictionary defined in tmstruct.py",
          "bases": [
            "TM"
          ],
          "methods": [
            {
              "name": "__init__",
              "line": 248,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_len",
              "line": 263,
              "description": "Check the length of the SCI message",
              "kind": "method"
            }
          ]
        },
        {
          "name": "NACK",
          "line": 269,
          "description": "NACK Class Definition. Reads the NACK response and parses it based on the dictionary defined in tmstruct.py",
          "bases": [
            "TM"
          ],
          "methods": [
            {
              "name": "__init__",
              "line": 272,
              "description": "",
              "kind": "method"
            },
            {
              "name": "check_len",
              "line": 285,
              "description": "Check the length of the NACK message",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/console_input_widget.py",
      "package": "widget_modules",
      "module": "console_input_widget",
      "description": "Provides `console_input_widget` module logic.",
      "functions": [
        {
          "name": "_resolve_eb_tc_func",
          "line": 78,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parse_command_token",
          "line": 97,
          "description": "Parse one console parameter using explicit operator-friendly rules.\n\n* ``0x``/``0X`` prefixed values are hexadecimal integers.\n* Digit-only values are decimal integers, including leading-zero forms\n  such as ``03``.\n* Decimal-point or scientific-notation values are floats.\n* Booleans and quoted/container literals retain the previous behaviour.",
          "kind": "function"
        },
        {
          "name": "_parse_command_params",
          "line": 129,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_resolve_command_handler",
          "line": 188,
          "description": "Resolve the correct TC backend for the active mode.",
          "kind": "function"
        },
        {
          "name": "_command_parameter_hint",
          "line": 196,
          "description": "Return inline help while a console command has too few parameters.",
          "kind": "function"
        },
        {
          "name": "create_console_input_widget",
          "line": 237,
          "description": "Create a simple command console with optional send callback.\n\nArgs:\n    state: Shared UI state dictionary.\n    commands: Optional command list for selector choices.\n    on_send: Optional callback invoked with command text when sent.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "ConsoleInputController",
          "line": 87,
          "description": "",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/widget_modules/detector_tab.py",
      "package": "widget_modules",
      "module": "detector_tab",
      "description": "Provides `detector_tab` module logic.",
      "functions": [
        {
          "name": "create_detector_tab",
          "line": 11,
          "description": "Build detector controls (legacy detector panel) for OB mode.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/file_dialog_window_widget.py",
      "package": "widget_modules",
      "module": "file_dialog_window_widget",
      "description": "Provides `file_dialog_window_widget` module logic.",
      "functions": [
        {
          "name": "create_dialog_root",
          "line": 10,
          "description": "Creates a hidden root window for the file dialog to ensure it appears on top of other windows.",
          "kind": "function"
        },
        {
          "name": "select_folder_dialog",
          "line": 25,
          "description": "Opens a folder selection dialog and returns the selected path.",
          "kind": "function"
        },
        {
          "name": "select_file_dialog",
          "line": 40,
          "description": "Opens a file selection dialog and returns the selected file path.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/log_terminal_widget.py",
      "package": "widget_modules",
      "module": "log_terminal_widget",
      "description": "Provides `log_terminal_widget` module logic.",
      "functions": [
        {
          "name": "create_log_terminal",
          "line": 97,
          "description": "Creates a log terminal using ui.log and a custom logging.Handler to display logs in the UI.",
          "kind": "function"
        },
        {
          "name": "set_log_display",
          "line": 151,
          "description": "Set the log display mode and logging level based on user selection.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "LogTerminalController",
          "line": 14,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "set_level",
              "line": 18,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "LogElementHandler",
          "line": 22,
          "description": "",
          "bases": [
            "Handler"
          ],
          "methods": [
            {
              "name": "__init__",
              "line": 38,
              "description": "",
              "kind": "method"
            },
            {
              "name": "emit",
              "line": 43,
              "description": "Emit a log record to the ui.log element.",
              "kind": "method"
            },
            {
              "name": "bind_level_radio",
              "line": 84,
              "description": "Bind the log level radio button to this handler for dynamic level changes.",
              "kind": "method"
            },
            {
              "name": "on_level_change",
              "line": 88,
              "description": "Update logger level and selected radio color based on level selection.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/main_ob_tab.py",
      "package": "widget_modules",
      "module": "main_ob_tab",
      "description": "Provides `main_ob_tab` module logic.",
      "functions": [
        {
          "name": "_on_cmd_pick",
          "line": 14,
          "description": "Update selected OB command in shared UI state.\n\nIf a callback is provided in state as ``on_main_ob_cmd_change``, invoke it\nwith the selected command value.",
          "kind": "function"
        },
        {
          "name": "create_main_ob_tab",
          "line": 31,
          "description": "Build OB command picker controls for the Main OB tab.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/mechanism_tab.py",
      "package": "widget_modules",
      "module": "mechanism_tab",
      "description": "Provides `mechanism_tab` module logic.",
      "functions": [
        {
          "name": "create_mechanism_tab",
          "line": 11,
          "description": "Build mechanism controls (legacy motor panel) for OB mode.",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/menu_widget.py",
      "package": "widget_modules",
      "module": "menu_widget",
      "description": "Provides `menu_widget` module logic.",
      "functions": [
        {
          "name": "_discover_eb_scripts",
          "line": 59,
          "description": "Find menu scripts exposing one callable ``run_*`` entry point.",
          "kind": "function"
        },
        {
          "name": "_script_uses_ebtc",
          "line": 86,
          "description": "Return whether a script entry point has imported the EBTC helper module.",
          "kind": "function"
        },
        {
          "name": "_invoke_script_entry_point",
          "line": 93,
          "description": "Call a script using the active OB/PSU port state when the function requires it.",
          "kind": "function"
        },
        {
          "name": "create_menu",
          "line": 143,
          "description": "Creates the menu for the application. The menu contains buttons to start/stop EB EGSE tools, select a log file, and take a log snapshot.",
          "kind": "function"
        },
        {
          "name": "_call_set_mode",
          "line": 528,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_set_hk_display_mode",
          "line": 563,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_log_psu_snapshot",
          "line": 598,
          "description": "Logs the current PSU readings to the info log.",
          "kind": "function"
        },
        {
          "name": "_log_snapshot",
          "line": 616,
          "description": "Takes a snapshot of the current logs and PSU readings, and logs them to the info log.",
          "kind": "function"
        },
        {
          "name": "_select_psu_log",
          "line": 622,
          "description": "Open a PSU log picker and register selected replay file in app state.",
          "kind": "function"
        },
        {
          "name": "_open_scope_settings_dialog",
          "line": 674,
          "description": "Dialog to find, test, and set the scope's VISA resource string.",
          "kind": "function"
        },
        {
          "name": "_open_ob_acq_settings_dialog",
          "line": 754,
          "description": "Collect per-run SCI chop targets and dark positions for OB_ACQ.",
          "kind": "function"
        },
        {
          "name": "_pause_selected_script",
          "line": 1060,
          "description": "Toggle pause/resume for a running script.",
          "kind": "function"
        },
        {
          "name": "_resume_selected_script",
          "line": 1085,
          "description": "Resume a paused running script.",
          "kind": "function"
        },
        {
          "name": "_abort_selected_script",
          "line": 1100,
          "description": "Abort a running script.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "MenuController",
          "line": 33,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "open",
              "line": 38,
              "description": "",
              "kind": "method"
            },
            {
              "name": "close",
              "line": 45,
              "description": "",
              "kind": "method"
            },
            {
              "name": "toggle",
              "line": 52,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/metrics_card_widget.py",
      "package": "widget_modules",
      "module": "metrics_card_widget",
      "description": "Provides `metrics_card_widget` module logic.",
      "functions": [
        {
          "name": "_safe_get_value",
          "line": 268,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_first_available_value",
          "line": 275,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_field_aliases",
          "line": 285,
          "description": "Return ordered OB field aliases available in tmstruct.\n\nNames are resolved using standalone OB HK fields, known embedded OB-in-EB\naliases, and OB_ prefixed variants when present in ``tmstruct.eb_hk``.",
          "kind": "function"
        },
        {
          "name": "_decoded_ob_value",
          "line": 323,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_coerce_float",
          "line": 368,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_coerce_bool",
          "line": 376,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_format_value",
          "line": 382,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_flag_true",
          "line": 401,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_has_any_asserted",
          "line": 411,
          "description": "",
          "kind": "function"
        },
        {
          "name": "decoded",
          "line": 418,
          "description": "Return a field in ADU or engineering units.\n\nEB fields continue to use ``hk_conversions.decode_field``. Native OB fields\nuse their standalone OB HK names and fall back to local conversions when\n``hk_conversions`` does not yet define those names.",
          "kind": "function"
        },
        {
          "name": "_hex_attr",
          "line": 464,
          "description": "Format an integer packet attribute as a zero-padded hexadecimal value.",
          "kind": "function"
        },
        {
          "name": "_tec_temp",
          "line": 477,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_tec_drive_current",
          "line": 490,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_thermal_setpoint",
          "line": 503,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_state_name",
          "line": 519,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_warm",
          "line": 526,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_parked",
          "line": 534,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_direction",
          "line": 541,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_stop",
          "line": 551,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ns_bool",
          "line": 562,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_eb_hk_specs",
          "line": 569,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_hk_specs",
          "line": 704,
          "description": "Metrics sourced directly from the standalone OB ``tmstruct.hk`` packet.",
          "kind": "function"
        },
        {
          "name": "_render_metric_grid",
          "line": 991,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_bind_metric_popups",
          "line": 1068,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_metrics_card",
          "line": 1095,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_default_eb_metrics_card",
          "line": 1108,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_default_ob_metrics_card",
          "line": 1153,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_packet_metrics_card",
          "line": 1221,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_status_mask_set",
          "line": 1252,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "MetricSpec",
          "line": 59,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "MetricPill",
          "line": 83,
          "description": "",
          "bases": [],
          "methods": []
        },
        {
          "name": "MetricsCardController",
          "line": 89,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "set_visible",
              "line": 95,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_no_data",
              "line": 101,
              "description": "",
              "kind": "method"
            },
            {
              "name": "update_from_packet",
              "line": 106,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "PacketMetricsCardController",
          "line": 199,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "set_no_data",
              "line": 204,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_mode",
              "line": 209,
              "description": "",
              "kind": "method"
            },
            {
              "name": "refresh",
              "line": 220,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/monitoring_limits.py",
      "package": "widget_modules",
      "module": "monitoring_limits",
      "description": "Configuration-backed monitoring limit registry.\n\nEB and OB configuration modules are the sources of numeric warning/alarm\nthresholds. Widgets and runtime protection code consume the typed specs in\nthis module so the parameter mapping is defined once.",
      "functions": [
        {
          "name": "_pair",
          "line": 79,
          "description": "Normalise a two-ended limit while preserving open ``None`` bounds.\n\nConfiguration uses ``None`` for one-sided checks (for example the TEC\nrail alarm).  A missing lower or upper endpoint therefore means\n\"unbounded\" rather than invalid configuration.",
          "kind": "function"
        },
        {
          "name": "_config_pair",
          "line": 103,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_required",
          "line": 109,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_required_finite",
          "line": 115,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_full_limit",
          "line": 123,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_limit",
          "line": 166,
          "description": "",
          "kind": "function"
        },
        {
          "name": "metric_limit_kwargs",
          "line": 173,
          "description": "Return the four ``MetricSpec`` limit fields for one configured key.",
          "kind": "function"
        },
        {
          "name": "mms_alarm_limits",
          "line": 184,
          "description": "Build the MMS alarm mapping from the shared configured registry.\n\nFPGA core is the OB 1V5 rail and FPGA I/O is the OB 3V3 rail.",
          "kind": "function"
        },
        {
          "name": "recommended_plot_limits",
          "line": 207,
          "description": "Derive a plot y-range from configured outer alarm bounds.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "MonitoringLimit",
          "line": 22,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "warning_by_display",
              "line": 30,
              "description": "",
              "kind": "method"
            },
            {
              "name": "alarm_by_display",
              "line": 38,
              "description": "",
              "kind": "method"
            }
          ]
        },
        {
          "name": "ObFdirParameter",
          "line": 48,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "limit",
              "line": 55,
              "description": "",
              "kind": "method"
            },
            {
              "name": "warning_limits",
              "line": 59,
              "description": "",
              "kind": "method"
            },
            {
              "name": "alarm_limits",
              "line": 63,
              "description": "",
              "kind": "method"
            },
            {
              "name": "warning_limits_real",
              "line": 67,
              "description": "",
              "kind": "method"
            },
            {
              "name": "alarm_limits_real",
              "line": 71,
              "description": "",
              "kind": "method"
            },
            {
              "name": "real_unit",
              "line": 75,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/packet_list_widget.py",
      "package": "widget_modules",
      "module": "packet_list_widget",
      "description": "Provides `packet_list_widget` module logic.",
      "functions": [
        {
          "name": "create_packet_list",
          "line": 220,
          "description": "Creates a packet list controller with a popup button.\n\nArgs:\n    state: Application state dict.\n    packet_viewer_controllers: Dict of packet viewer controllers to update on selection.\n\nReturns:\n    PacketListController for external packet updates.",
          "kind": "function"
        },
        {
          "name": "format_packet_value",
          "line": 252,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "PacketListController",
          "line": 15,
          "description": "Controller for the packet list viewer.",
          "bases": [],
          "methods": [
            {
              "name": "__post_init__",
              "line": 25,
              "description": "Initialize packet storage if not provided.",
              "kind": "method"
            },
            {
              "name": "add_packet",
              "line": 30,
              "description": "Add a packet to the list. Keeps the list at max length.",
              "kind": "method"
            },
            {
              "name": "_update_table",
              "line": 72,
              "description": "Refresh the table display with current rows.",
              "kind": "method"
            },
            {
              "name": "show_popup",
              "line": 77,
              "description": "Show the packet list popup dialog.",
              "kind": "method"
            },
            {
              "name": "_create_popup",
              "line": 83,
              "description": "Lazily create the popup dialog on first use.",
              "kind": "method"
            },
            {
              "name": "_show_packet_popup",
              "line": 194,
              "description": "Show a popup displaying the selected packet details.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/packet_viewer_widget.py",
      "package": "widget_modules",
      "module": "packet_viewer_widget",
      "description": "Provides `packet_viewer_widget` module logic.",
      "functions": [
        {
          "name": "_sanitize_filename",
          "line": 50,
          "description": "Strip characters that are unsafe for a filename, keeping it non-empty.",
          "kind": "function"
        },
        {
          "name": "_build_combined_plot_figure",
          "line": 56,
          "description": "Stack the SWIR/MWIR figures into a single combined figure.",
          "kind": "function"
        },
        {
          "name": "_write_plot_files",
          "line": 80,
          "description": "Write the SWIR/MWIR figures, stacked into one combined plot, in the given formats.",
          "kind": "function"
        },
        {
          "name": "_plotly_figure_with_modebar",
          "line": 97,
          "description": "Force Plotly's modebar (with its built-in download/save button) always visible.\n\n``ui.plotly`` only forwards a ``config`` when the figure is passed as a plain\ndict, and Plotly.js otherwise defaults to showing the modebar on hover only.",
          "kind": "function"
        },
        {
          "name": "create_packet_viewer",
          "line": 520,
          "description": "Creates a packet viewer UI component and returns its controller for updates.",
          "kind": "function"
        },
        {
          "name": "create_telemetry_list",
          "line": 697,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "PacketViewerController",
          "line": 114,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "refresh",
              "line": 129,
              "description": "Refresh values currently available in state.",
              "kind": "method"
            },
            {
              "name": "increment",
              "line": 139,
              "description": "Backward-compatible counter update used by existing callers.",
              "kind": "method"
            },
            {
              "name": "set_packet_type",
              "line": 143,
              "description": "Set the current packet type and refresh displayed values accordingly.",
              "kind": "method"
            },
            {
              "name": "update_from_packet",
              "line": 156,
              "description": "Store and render one decoded TM packet.\n\npacket_type supports: EB_HK, EB_POST, EB_SCI, OB_HK, OB_SCI.\npacket_data can be a dict or an object with __dict__ (e.g. SimpleNamespace).",
              "kind": "method"
            },
            {
              "name": "shift_sci_packet",
              "line": 200,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_sci_packet",
              "line": 204,
              "description": "",
              "kind": "method"
            },
            {
              "name": "shift_sci_point",
              "line": 208,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_sci_point",
              "line": 213,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_render_sci_panel",
              "line": 361,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_format_measurement_config",
              "line": 439,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_format_acquisition_mode",
              "line": 452,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_format_sci_temp_value",
              "line": 456,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_format_sci_packet_number",
              "line": 463,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_render_values",
              "line": 469,
              "description": "Render the given packet values in the UI, matching field names to labels.",
              "kind": "method"
            },
            {
              "name": "_format_value",
              "line": 486,
              "description": "Format a telemetry field value for display, with special handling for certain types.",
              "kind": "method"
            },
            {
              "name": "_coerce_packet_dict",
              "line": 509,
              "description": "Coerce a raw packet into a dictionary for easier processing.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/parameter_explorer.py",
      "package": "widget_modules",
      "module": "parameter_explorer",
      "description": "Provides `parameter_explorer` module logic.",
      "functions": [
        {
          "name": "create_hk_parameter_explorer",
          "line": 26,
          "description": "Create HK parameter explorer card with dropdown and dynamic plot spawning.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "HKParameterExplorerController",
          "line": 19,
          "description": "Controller for HK parameter explorer.",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/widget_modules/parent_window_widget.py",
      "package": "widget_modules",
      "module": "parent_window_widget",
      "description": "Provides `parent_window_widget` module logic.",
      "functions": [
        {
          "name": "build_ui",
          "line": 48,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/plot_widget.py",
      "package": "widget_modules",
      "module": "plot_widget",
      "description": "Provides `plot_widget` module logic.",
      "functions": [
        {
          "name": "create_plot_card",
          "line": 71,
          "description": "Create a generic plot card.\n\nArgs:\n    title: Card title.\n    series: One entry per plotted line, each with a label and colour.\n    y_label: Y-axis label (e.g. \"mA\", \"\u00b0C\", \"V\").\n    y_limits: Fixed (ymin, ymax) applied at creation.  Ignored when\n        *mode_limits* provides a value for the current mode.\n    mode_limits: Optional per-mode (ymin, ymax) updated by set_mode().\n    display_limits: Optional REAL/ADU axis limits updated by\n        set_display_mode(). These take priority over mode_limits.\n    limit_bands: Warning/alarm bands rendered as horizontal dashed lines.\n    limit: Number of x-points to keep in the rolling window.\n    show_toggles: When True, renders a per-series checkbox row inside the\n        card so individual series can be shown or hidden at runtime.\n    show_title: When False, suppresses both card and axis titles.\n    plot_height_class: Tailwind height class for the plot area.\n    show_legend: Force legend visibility. Defaults to visible when\n        there is more than one series.\nn_series = len(series)",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "SeriesConfig",
          "line": 29,
          "description": "Configuration for a single plotted series.\n\n``modes`` restricts the series to selected EGSE modes. ``None`` means the\nseries is available in both OB and EB.",
          "bases": [],
          "methods": []
        },
        {
          "name": "LimitBandConfig",
          "line": 43,
          "description": "Warning/alarm bounds rendered as horizontal dashed reference lines.\n\n``warning_limits`` and ``alarm_limits`` are nested mappings of\n``EGSE mode -> display mode -> (low, high)``.  Use ``\"*\"`` as the EGSE\nmode key when the same limits apply in both OB and EB modes.",
          "bases": [],
          "methods": []
        },
        {
          "name": "PlotCardController",
          "line": 60,
          "description": "",
          "bases": [],
          "methods": []
        }
      ]
    },
    {
      "path": "src/widget_modules/popup_widget.py",
      "package": "widget_modules",
      "module": "popup_widget",
      "description": "Provides `popup_widget` module logic.",
      "functions": [
        {
          "name": "show_message",
          "line": 10,
          "description": "",
          "kind": "function"
        },
        {
          "name": "show_flag_popup",
          "line": 18,
          "description": "Show a popup with decoded flag bits for the selected metric.",
          "kind": "function"
        },
        {
          "name": "show_details_popup",
          "line": 63,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": []
    },
    {
      "path": "src/widget_modules/psu_widget.py",
      "package": "widget_modules",
      "module": "psu_widget",
      "description": "Provides `psu_widget` module logic.",
      "functions": [
        {
          "name": "_safe_get_client",
          "line": 25,
          "description": "Return the client's object if it still exists, otherwise None.",
          "kind": "function"
        },
        {
          "name": "is_ui_element_alive",
          "line": 35,
          "description": "Return True only when a NiceGUI element still belongs to a live client.",
          "kind": "function"
        },
        {
          "name": "try_set_element_value",
          "line": 42,
          "description": "Attempt to set a NiceGUI value only when the element still belongs to a live client.",
          "kind": "function"
        },
        {
          "name": "set_component_busy",
          "line": 53,
          "description": "",
          "kind": "function"
        },
        {
          "name": "title_hides_plot",
          "line": 69,
          "description": "Return True when the PSU title indicates a ROV HTR channel.",
          "kind": "function"
        },
        {
          "name": "title_shows_lisn",
          "line": 75,
          "description": "Return True when the PSU title indicates the +28V profile.",
          "kind": "function"
        },
        {
          "name": "_is_eb_mode",
          "line": 81,
          "description": "",
          "kind": "function"
        },
        {
          "name": "should_send_ret_tc_for_eb_enable",
          "line": 88,
          "description": "Return True when an EB-mode PSU enable should trigger an immediate RET TC.",
          "kind": "function"
        },
        {
          "name": "emit_eb_ret_tc_for_psu_toggle",
          "line": 93,
          "description": "Send an immediate RET TC when enabling PSU channels in EB mode.",
          "kind": "function"
        },
        {
          "name": "create_psu_channel_card",
          "line": 242,
          "description": "Create a PSU channel card with a plot and enable switch.",
          "kind": "function"
        },
        {
          "name": "create_voltage_mode_selector",
          "line": 408,
          "description": "Create a voltage mode selector (MIN/NOM/MAX) for PSU channels.",
          "kind": "function"
        },
        {
          "name": "create_ob_master_channels_toggle",
          "line": 448,
          "description": "Create OB-only master toggle for CH1-CH3 and return mode/value sync callbacks.",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "PsuChannelController",
          "line": 118,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__post_init__",
              "line": 132,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_visible",
              "line": 135,
              "description": "",
              "kind": "method"
            },
            {
              "name": "apply_profile",
              "line": 141,
              "description": "",
              "kind": "method"
            },
            {
              "name": "push_sample",
              "line": 180,
              "description": "Push a new sample to the channel's plot and update the value label.\n\nA fixed 5-sample moving average is plotted to smooth high-rate PSU current\nsamples before display updates.",
              "kind": "method"
            },
            {
              "name": "ingest_sample",
              "line": 189,
              "description": "Ingest one raw current sample into the moving-average buffer.",
              "kind": "method"
            },
            {
              "name": "push_smoothed",
              "line": 198,
              "description": "Push the current moving-average value to the plot.",
              "kind": "method"
            },
            {
              "name": "set_status_indicator",
              "line": 205,
              "description": "",
              "kind": "method"
            },
            {
              "name": "set_enabled_from_psu",
              "line": 215,
              "description": "Synchronize UI switch state from live PSU status without issuing commands.",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/traffic_light_widget.py",
      "package": "widget_modules",
      "module": "traffic_light_widget",
      "description": "Provides `traffic_light_widget` module logic.",
      "functions": [
        {
          "name": "_ensure_alarm_light_css",
          "line": 14,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_traffic_lights",
          "line": 260,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "AlarmLight",
          "line": 56,
          "description": "",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 57,
              "description": "Creates an alarm light with a label. The light can be set to OK or Fault state, and clicking on it will show a dialog with details.",
              "kind": "method"
            },
            {
              "name": "_create_fault_widget",
              "line": 76,
              "description": "Creates the UI elements for the fault light and its dialog.",
              "kind": "method"
            },
            {
              "name": "_refresh_from_sources",
              "line": 99,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_severity_from_details",
              "line": 131,
              "description": "Return alarm for alarm/error details, warning for all other active details.",
              "kind": "method"
            },
            {
              "name": "_refresh_light",
              "line": 140,
              "description": "Refresh the light as green, amber, or red from the current severity.",
              "kind": "method"
            },
            {
              "name": "set_fault_state",
              "line": 145,
              "description": "Sets the fault state to OK or Fault, and updates the details if provided.",
              "kind": "method"
            },
            {
              "name": "update_from_faults",
              "line": 160,
              "description": "Updates the fault state based on source-specific fault names and active status.",
              "kind": "method"
            },
            {
              "name": "reset_acknowledgements",
              "line": 165,
              "description": "Forget muted alarm acknowledgements so future repeats are visible.",
              "kind": "method"
            },
            {
              "name": "reset_latches",
              "line": 172,
              "description": "Reset transient latch state while preserving the ignored-details list.",
              "kind": "method"
            },
            {
              "name": "clear_selected_faults",
              "line": 178,
              "description": "Ignore the selected details while leaving other active alarms visible.",
              "kind": "method"
            },
            {
              "name": "clear_fault",
              "line": 192,
              "description": "Clear the currently displayed fault without adding it to the ignored list.\n\nThe underlying source remains untouched. If it is still active, the next\ntelemetry update will raise it again. Existing ignored selections are\npreserved.",
              "kind": "method"
            },
            {
              "name": "show_fault_dialog",
              "line": 205,
              "description": "Shows a dialog with the current fault details.",
              "kind": "method"
            },
            {
              "name": "set_visible",
              "line": 253,
              "description": "",
              "kind": "method"
            }
          ]
        }
      ]
    },
    {
      "path": "src/widget_modules/ui_runtime_controller.py",
      "package": "widget_modules",
      "module": "ui_runtime_controller",
      "description": "Provides `ui_runtime_controller` module logic.",
      "functions": [
        {
          "name": "_psu_channel_4_voltage",
          "line": 48,
          "description": "Return the measured EB PSU output voltage when it is available.",
          "kind": "function"
        },
        {
          "name": "_model_consumption_values",
          "line": 62,
          "description": "Use PFM's configured state values for the GUI's FM model selection.",
          "kind": "function"
        },
        {
          "name": "_expected_consumption_ma",
          "line": 70,
          "description": "Select workbook current expectations matching the measured PSU voltage.",
          "kind": "function"
        },
        {
          "name": "append_violation",
          "line": 123,
          "description": "",
          "kind": "function"
        },
        {
          "name": "limit_tuple",
          "line": 133,
          "description": "",
          "kind": "function"
        },
        {
          "name": "set_eb_only_test_mode",
          "line": 139,
          "description": "Apply session-wide no-OB masks without changing MMS enablement or latches.",
          "kind": "function"
        },
        {
          "name": "mms_reasons",
          "line": 157,
          "description": "Evaluate MMS faults; zero OB_HK_ID marks unavailable relayed OB readings.",
          "kind": "function"
        },
        {
          "name": "violates_limits",
          "line": 230,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_fdir_display_mode",
          "line": 248,
          "description": "Return the active HK presentation mode used by logs and dialogs.",
          "kind": "function"
        },
        {
          "name": "_format_ob_fdir_number",
          "line": 254,
          "description": "Format one FDIR engineering value without unnecessary trailing zeros.",
          "kind": "function"
        },
        {
          "name": "_ob_fdir_real_value",
          "line": 269,
          "description": "Convert one normalised standalone-OB ADU to its engineering value.",
          "kind": "function"
        },
        {
          "name": "_format_ob_fdir_measurement",
          "line": 279,
          "description": "Format value and limits in the operator-selected REAL/ADU mode.",
          "kind": "function"
        },
        {
          "name": "_ob_fdir_simulator_state",
          "line": 305,
          "description": "Return persistent standalone-OB FDIR simulator state.\n\nWarning and alarm flags are independently latched, matching the two FDIR\nbitmaps reported by EB telemetry. They remain asserted after the analogue\nvalue returns in range and are cleared only by reset_ob_fdir_simulator().",
          "kind": "function"
        },
        {
          "name": "_ob_fdir_bitmask",
          "line": 329,
          "description": "Build the aggregate bitmap using tmstruct.eb_fdir_flags ordering.",
          "kind": "function"
        },
        {
          "name": "_attach_simulated_ob_fdir_fields",
          "line": 338,
          "description": "Expose simulated fields on standalone OB HK packets when mutable.",
          "kind": "function"
        },
        {
          "name": "_ob_psu_protection_state",
          "line": 365,
          "description": "Return persistent OB PSU protection/action state.",
          "kind": "function"
        },
        {
          "name": "_request_ob_psu_emergency_shutdown",
          "line": 389,
          "description": "Request a non-blocking PSU emergency shutdown once per protection latch.",
          "kind": "function"
        },
        {
          "name": "_open_ob_psu_shutdown_dialog",
          "line": 447,
          "description": "Ask the operator whether warning/error/thermistor conditions should shut down the PSU.",
          "kind": "function"
        },
        {
          "name": "_reset_ob_psu_protection_actions",
          "line": 519,
          "description": "Reset trigger de-duplication state without changing the physical PSU state.",
          "kind": "function"
        },
        {
          "name": "simulate_ob_fdir",
          "line": 541,
          "description": "Evaluate and latch standalone-OB FDIR warning/alarm conditions.\n\nClassification is mutually exclusive for each parameter:\n\n* inside warning limits: no new FDIR\n* outside warning but inside alarm limits: warning\n* outside alarm limits: alarm\n\nAlarm severity supersedes a previously latched warning for the same\nparameter.  Latches remain asserted until reset_ob_fdir_simulator().",
          "kind": "function"
        },
        {
          "name": "simulated_ob_fdir_details",
          "line": 696,
          "description": "Return display strings for all latched standalone-OB FDIRs.",
          "kind": "function"
        },
        {
          "name": "reset_ob_fdir_simulator",
          "line": 706,
          "description": "Clear all simulated OB FDIR latches after a successful Clear_Errors TC.",
          "kind": "function"
        },
        {
          "name": "clear_force_pause",
          "line": 740,
          "description": "Release a previously requested forced pause.",
          "kind": "function"
        },
        {
          "name": "is_force_paused",
          "line": 746,
          "description": "Return True when script execution is held by a forced pause.",
          "kind": "function"
        },
        {
          "name": "notify",
          "line": 751,
          "description": "Send a UI notification that is safe to call from any thread.\n\nUses ``loop.call_soon_threadsafe`` to enqueue the notification message\ndirectly into each connected client's outbox on the NiceGUI event loop\nthread.  This mirrors what ``ui.notify`` does internally but is safe to\ncall from background threads (e.g. scripts running via ``run.io_bound``).",
          "kind": "function"
        },
        {
          "name": "notify_negative",
          "line": 775,
          "description": "",
          "kind": "function"
        },
        {
          "name": "notify_positive",
          "line": 779,
          "description": "",
          "kind": "function"
        },
        {
          "name": "notify_script_done",
          "line": 783,
          "description": "Notify the user that the script has completed.",
          "kind": "function"
        },
        {
          "name": "notify_script_pause",
          "line": 788,
          "description": "Notify the user that the script is paused, showing progress.",
          "kind": "function"
        },
        {
          "name": "begin_ob_sci_capture",
          "line": 793,
          "description": "Start a new OB scan capture and discard pre-scan SCI queue residue.",
          "kind": "function"
        },
        {
          "name": "end_ob_sci_capture",
          "line": 818,
          "description": "Close a capture after the telemetry poller drains its remaining points.",
          "kind": "function"
        },
        {
          "name": "cancel_ob_sci_capture",
          "line": 827,
          "description": "Cancel a failed scan without publishing its partial points as a packet.",
          "kind": "function"
        },
        {
          "name": "_ob_sci_capture_snapshot",
          "line": 838,
          "description": "",
          "kind": "function"
        },
        {
          "name": "get_ob_sci_scans",
          "line": 845,
          "description": "Return all stitched OB scans retained for this application process.",
          "kind": "function"
        },
        {
          "name": "_complete_ob_sci_capture_if_drained",
          "line": 851,
          "description": "Atomically complete a closing capture once no decoded points remain.",
          "kind": "function"
        },
        {
          "name": "replay_ob_sci_log",
          "line": 868,
          "description": "Replay an OB ``*_SCI.LOG`` through the live capture/queue pipeline.\n\nThis is intended for UI integration testing: it exercises the same queue,\ncapture, stitching, and plot-button path as live OB telemetry.",
          "kind": "function"
        },
        {
          "name": "_render_message_lines",
          "line": 1033,
          "description": "Render a popup message line by line, colouring pass/warning/error lines green/yellow/red.",
          "kind": "function"
        },
        {
          "name": "_remove_force_pause_popup",
          "line": 1048,
          "description": "Remove either the current non-modal popup or a legacy dialog safely.",
          "kind": "function"
        },
        {
          "name": "_open_force_pause_dialogs",
          "line": 1059,
          "description": "Open (or refresh) a non-modal force-pause result for each client.",
          "kind": "function"
        },
        {
          "name": "_close_force_pause_dialogs",
          "line": 1111,
          "description": "Close all active force-pause dialogs.",
          "kind": "function"
        },
        {
          "name": "request_confirmation",
          "line": 1157,
          "description": "Show a confirmation dialog and block until the user responds. Safe to call from a background script thread.\n\nBuilds the dialog on the NiceGUI event loop thread (mirroring ``notify``'s\nthreadsafe pattern) since UI elements cannot be created directly from a\nbackground thread. Returns True if confirmed, False if cancelled or the\nscript is aborted while waiting.",
          "kind": "function"
        },
        {
          "name": "request_choice",
          "line": 1225,
          "description": "Show a selection dialog and block until the user responds. Safe to call from a background script thread.\n\nReturns the selected option, or None if cancelled or the script is aborted while waiting.",
          "kind": "function"
        },
        {
          "name": "request_repeat_acquisition",
          "line": 1280,
          "description": "Pause after a science acquisition; return True if the operator wants to repeat it.",
          "kind": "function"
        },
        {
          "name": "handle_script_check_failure",
          "line": 1295,
          "description": "Ask whether the operator wants to continue after a script check failure.\n\nThis is the callback expected by ``scripts_modules.OB_FFT.report_check``.\nReturn ``True`` to continue the script despite the failed check, or ``False``\nto let ``background_checks.report_check`` raise and stop the script.",
          "kind": "function"
        },
        {
          "name": "request_force_pause",
          "line": 1327,
          "description": "Report an optional check result, then pause until the user resumes or aborts.\n\nWhen ``errors`` is supplied, an empty list displays a green passed result and\na non-empty list displays a red failed result. ``passed`` can be supplied for\nchecks which already produced a boolean result. If neither is supplied, this\nretains the original message-only, neutral pause behaviour.\n\nUnlike ``report_check``, a failed check is deliberately not raised here: the\npersistent dialog remains open and execution stays blocked until Resume in\nScript Controls clears the pause (or the script is aborted).",
          "kind": "function"
        },
        {
          "name": "consumption_check",
          "line": 1382,
          "description": "Checks PSU current for the given state(s) and current OB model.\nAccepts a single state name (str) or a list of state names.\nSums expected values for all provided states.\nAppends error to errors if out of range.\nModel is read from app.state.current_model.\n\nIf latest_hk is provided, verify_heater_states() is called automatically and the\nactive heater states ([\"MechHTR\", \"DetHTR\"] subset) are appended to state_names.",
          "kind": "function"
        },
        {
          "name": "get_smoothed_psu_sample",
          "line": 1450,
          "description": "Read PSU queue samples and return a sample with MA-smoothed current fields.\n\nThe first sample is read with timeout. Any immediately available additional\nsamples are drained up to *window_samples* to build a fixed-size moving\naverage used by script-side current checks.",
          "kind": "function"
        },
        {
          "name": "resolve_consumption_bounds",
          "line": 1500,
          "description": "Resolve expected PSU_EB_I bounds for the requested state(s).",
          "kind": "function"
        },
        {
          "name": "windowed_consumption_check",
          "line": 1540,
          "description": "Run a repeatable PSU consumption check over a short time window.\n\nSamples are MA-smoothed per sample via `get_smoothed_psu_sample`.\nPass/fail is decided by whether the window median lies within expected\nbounds. Returns the median measured current in mA.",
          "kind": "function"
        },
        {
          "name": "apply_psu_sample",
          "line": 1658,
          "description": "",
          "kind": "function"
        },
        {
          "name": "build_replay_psu_sample",
          "line": 1666,
          "description": "",
          "kind": "function"
        },
        {
          "name": "card_channel_preferences",
          "line": 1696,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_poll_psu",
          "line": 1707,
          "description": "Create PSU polling callback bound to the current UI state and cards.",
          "kind": "function"
        },
        {
          "name": "create_set_psu_card_profiles",
          "line": 1814,
          "description": "Create mode-dependent PSU card profile callback bound to PSU card controllers.",
          "kind": "function"
        },
        {
          "name": "create_set_psu_log_path",
          "line": 1856,
          "description": "Create PSU replay-log setter callback bound to current state.",
          "kind": "function"
        },
        {
          "name": "ingest_live_psu_sample",
          "line": 1885,
          "description": "Feed live PSU samples into MA buffers without plotting each one.",
          "kind": "function"
        },
        {
          "name": "reset_psu_replay",
          "line": 1895,
          "description": "",
          "kind": "function"
        },
        {
          "name": "update_psu_cards",
          "line": 1905,
          "description": "",
          "kind": "function"
        },
        {
          "name": "update_psu_readings",
          "line": 1918,
          "description": "",
          "kind": "function"
        },
        {
          "name": "perform_acq_check_sync",
          "line": 1944,
          "description": "Synchronous acquisition wait helper. Blocks until acquisition completes or timeout/abort.\n\nCompletion is determined by firmware state: waits for CURRENT_OPERATING_STATE to\nenter 0x08 (Acquisition), then waits for it to leave 0x08 (back to Standby/Safe).\nThis is correct regardless of acquisition mode, sample spacing, or packet count.\n\nFor mode 2 (Fixed-point) acquisitions the firmware runs a setup phase (ADC\ninitialisation / pre-scan) *inside* the 0x08 state before data collection begins.\nThe firmware enforces a minimum spacing of 250 ms even when a smaller value is\nconfigured.  The timeout is therefore:\n\n    timeout = acq_duration_s + setup_overhead + 120 s safety margin\n\nwhere setup_overhead = (effective_spacing_ms / 250) * 360 s  (6 min at the 250 ms\nminimum, scaling linearly for larger spacings).\neffective_spacing_ms = max(acq_sample_time_ms, 250) when acq_sample_time_ms > 0,\notherwise 250 ms is assumed.\n\nAll other modes default to 300 s.\n\nArgs:\n    acq_mode: acquisition mode (2 = Fixed-point; others use the default 300 s timeout).\n    acq_duration_s: ACQ_DURATION field from SET_ACQ_CONFIGS, in seconds.\n    acq_timeout_s: override the computed timeout (seconds).\n    acq_sample_time_ms: ACQ_SAMPLE_TIME field from SET_ACQ_CONFIGS, in ms.\n        Used to compute effective spacing; values below 250 are clamped to 250.\n    check_state6: run the t+150s State 6 power consumption check.\n    readings: optional output for the measured State 6 and completion readings.\n    errors_out: optional output for State 6 power-check errors.\n\nThis can be called from synchronous script code (e.g. inside `run_fft`).\nFor async callers, use `await perform_acq_check()` which delegates to `run.io_bound`.",
          "kind": "function"
        },
        {
          "name": "_sci_delta",
          "line": 2135,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_warn_if_sci_packets_missing",
          "line": 2142,
          "description": "Warn when the EB HK counter says SCI packets were sent but fewer arrived in the RS422 log.",
          "kind": "function"
        },
        {
          "name": "perform_hk_check",
          "line": 2167,
          "description": "Perform HK or POST check as in ebgui, returning a result dict.\nArgs:\n    hk: Housekeeping packet object (for regular HK)\n    post: POST packet object (for post HK)\n    hk_type: 'hk' for regular HK, 'post' for POST check\nReturns:\n    dict with keys: 'passed' (bool), 'details' (list of str)",
          "kind": "function"
        },
        {
          "name": "perform_homing_check_sync",
          "line": 2341,
          "description": "Synchronous homing wait helper. Blocks until HOMING_COMPLETE or timeout/abort.\n\nThis can be called from synchronous script code (e.g. inside `run_emc_init`).\nFor async callers, use `await perform_homing_check()` which delegates to `run.io_bound`.",
          "kind": "function"
        },
        {
          "name": "perform_park_check_sync",
          "line": 2393,
          "description": "Wait for fresh HK telemetry to confirm that the mechanism is parked.",
          "kind": "function"
        },
        {
          "name": "verify_heater_states",
          "line": 2447,
          "description": "",
          "kind": "function"
        },
        {
          "name": "verify_sci_toggle_off",
          "line": 2625,
          "description": "",
          "kind": "function"
        },
        {
          "name": "is_valid_post_packet",
          "line": 2650,
          "description": "",
          "kind": "function"
        },
        {
          "name": "pull_post_after_ret",
          "line": 2654,
          "description": "Read cached POST telemetry without consuming the UI's packet queue.",
          "kind": "function"
        },
        {
          "name": "pull_psu_after_ret",
          "line": 2681,
          "description": "Return a fresh PSU monitor sample after RET without draining the plot queue.",
          "kind": "function"
        },
        {
          "name": "_record_state_check_report",
          "line": 2692,
          "description": "Expose the samples used by a check without fetching different telemetry.",
          "kind": "function"
        },
        {
          "name": "verify_power_state",
          "line": 2720,
          "description": "Verify the OB is in the expected power state.\n\nFetches the latest HK sample and checks PSU consumption for *state*, then\nperforms additional HK field checks appropriate for that state. State7\nuses a five-second moving window and checks the median of its smoothed PSU\nreadings, requiring motor motion during at least half of the window:\n\nState2  \u2014 OB Heating:           heater verification (via consumption_check)\nState3  \u2014 OB Heating + Boards:  State2 checks + mech/det boards enabled\nState4  \u2014 OB Heating + TEC:      State3 checks + configured TEC current check\nState5  \u2014 Boards + TEC:          boards enabled + configured TEC current check\nState7  \u2014 All Active:           State4 checks + windowed current + motor moving\n\nReturns (msg, passed) \u2014 the same contract as verify_safe_ret / verify_standby_ret.\nWhen *after_hk_sequence* is supplied, the check waits for HK newer than that marker.\nOptional readings/errors_out containers receive the actual check measurements\nand errors for structured script pause reports.",
          "kind": "function"
        },
        {
          "name": "verify_safe_ret",
          "line": 2844,
          "description": "Verify SAFE RET, optionally requiring POST newer than a sequence marker.",
          "kind": "function"
        },
        {
          "name": "_wait_for_settled_hk",
          "line": 2897,
          "description": "Poll HK packets newer than *after_hk_sequence* until the flag check passes.\n\nA HK packet that arrives right after STANDBY can still reflect a\ntransitional state (e.g. INSTRUMENT_STATUS_FLAGS briefly reading 1028\ninstead of the settled 25604) before a later packet catches up. Keep\naccepting newer packets within the timeout budget instead of failing on\nwhichever one happens to arrive first.",
          "kind": "function"
        },
        {
          "name": "verify_standby_ret",
          "line": 2925,
          "description": "Verify STANDBY RET, optionally collecting readings/errors for a pause report.",
          "kind": "function"
        },
        {
          "name": "wait_while_paused",
          "line": 2999,
          "description": "Block the calling (script) thread while Pause is active; still honors Stop.\n\nThis is the single shared gate scripts/checks should call before doing any\nwork (sending a command, sleeping, taking a reading) so Pause stops the whole\nscript rather than only the OB command path.",
          "kind": "function"
        },
        {
          "name": "abortible_sleep",
          "line": 3012,
          "description": "Sleep while allowing Stop to interrupt and Pause to hold the countdown.",
          "kind": "function"
        },
        {
          "name": "abortible_sleep_with_progress",
          "line": 3090,
          "description": "Sleep like ``abortible_sleep`` but show a live-updating progress notification.\n\nIntended for long waits (heater thermal response, settle delays, etc.) so the\noperator can see what the script is doing instead of a silent multi-second gap.",
          "kind": "function"
        },
        {
          "name": "clear_abort",
          "line": 3125,
          "description": "",
          "kind": "function"
        },
        {
          "name": "clear_pause",
          "line": 3129,
          "description": "",
          "kind": "function"
        },
        {
          "name": "finish_script",
          "line": 3134,
          "description": "Clear running state and reset control events.",
          "kind": "function"
        },
        {
          "name": "get_script_control",
          "line": 3143,
          "description": "Return the runtime script control dictionary.\n\nKeys: `running` (bool), `pause_event` (threading.Event),\n`abort_event` (threading.Event), `current_script` (optional name).",
          "kind": "function"
        },
        {
          "name": "is_aborted",
          "line": 3152,
          "description": "",
          "kind": "function"
        },
        {
          "name": "is_paused",
          "line": 3156,
          "description": "",
          "kind": "function"
        },
        {
          "name": "is_script_running",
          "line": 3160,
          "description": "",
          "kind": "function"
        },
        {
          "name": "request_abort",
          "line": 3164,
          "description": "",
          "kind": "function"
        },
        {
          "name": "request_pause",
          "line": 3168,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_show_pause_banner",
          "line": 3173,
          "description": "Show a persistent, unmissable 'Script Paused' banner (unlike a transient notify).",
          "kind": "function"
        },
        {
          "name": "_hide_pause_banner",
          "line": 3203,
          "description": "Dismiss the persistent 'Script Paused' banner for all clients.",
          "kind": "function"
        },
        {
          "name": "start_script",
          "line": 3226,
          "description": "Mark a script as running and clear control events.",
          "kind": "function"
        },
        {
          "name": "toggle_pause",
          "line": 3236,
          "description": "",
          "kind": "function"
        },
        {
          "name": "apply_theme_to_ui",
          "line": 3256,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_set_theme",
          "line": 3283,
          "description": "Create a theme setter callback bound to current UI controllers.",
          "kind": "function"
        },
        {
          "name": "active_flag_names",
          "line": 3342,
          "description": "",
          "kind": "function"
        },
        {
          "name": "any_flag",
          "line": 3352,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_ob_adc12",
          "line": 3356,
          "description": "Normalise a standalone OB ADC field to a 12-bit ADU value.\n\nNative ``tmstruct.hk`` packets normally expose the ADC as an already\nnormalised 0..4095 value.  The fallback also accepts a 16-bit left-aligned\nrepresentation used by some older decoders.",
          "kind": "function"
        },
        {
          "name": "decode_plot_field",
          "line": 3375,
          "description": "",
          "kind": "function"
        },
        {
          "name": "decode_tuple",
          "line": 3443,
          "description": "",
          "kind": "function"
        },
        {
          "name": "decoded",
          "line": 3459,
          "description": "",
          "kind": "function"
        },
        {
          "name": "drain_packet_queue",
          "line": 3469,
          "description": "",
          "kind": "function"
        },
        {
          "name": "eb_alarm_details",
          "line": 3495,
          "description": "",
          "kind": "function"
        },
        {
          "name": "log_new_hk_alarm_details",
          "line": 3510,
          "description": "",
          "kind": "function"
        },
        {
          "name": "ob_alarm_details",
          "line": 3525,
          "description": "",
          "kind": "function"
        },
        {
          "name": "update_hk_alarm_lights",
          "line": 3540,
          "description": "",
          "kind": "function"
        },
        {
          "name": "update_packet_viewer",
          "line": 3579,
          "description": "",
          "kind": "function"
        },
        {
          "name": "_record_sci_temperatures",
          "line": 3596,
          "description": "Remember the latest raw SCI temperatures so HK-rate plots can carry them forward.",
          "kind": "function"
        },
        {
          "name": "_push_sci_temperature_plot",
          "line": 3605,
          "description": "Plot SCI temperatures once, at the timestamp of their SCI packet.",
          "kind": "function"
        },
        {
          "name": "update_plot_cards",
          "line": 3642,
          "description": "",
          "kind": "function"
        },
        {
          "name": "start_rs422_replay",
          "line": 3765,
          "description": "Start replaying decoded RS422 telemetry through the live UI queues.",
          "kind": "function"
        },
        {
          "name": "stop_rs422_replay",
          "line": 3809,
          "description": "Stop playback, discard its queued packets, and restore live log polling.",
          "kind": "function"
        },
        {
          "name": "_eb_sci_packet_identity",
          "line": 3825,
          "description": "Prefer the source-log position so packets sharing header values are retained.",
          "kind": "function"
        },
        {
          "name": "advance_rs422_replay",
          "line": 3844,
          "description": "Queue packets whose recorded timestamps have elapsed at the selected speed.",
          "kind": "function"
        },
        {
          "name": "create_poll_tm",
          "line": 3885,
          "description": "Create TM polling callback bound to current controllers and state.",
          "kind": "function"
        },
        {
          "name": "disable_ob5v",
          "line": 4352,
          "description": "",
          "kind": "function"
        },
        {
          "name": "create_set_mode",
          "line": 4481,
          "description": "Create a mode setter callback bound to current state and app.",
          "kind": "function"
        },
        {
          "name": "dispatch_ob_tc",
          "line": 4552,
          "description": "Send an OB TC using the shared OB port lock when available.",
          "kind": "function"
        },
        {
          "name": "dispatch_eb_tc",
          "line": 4577,
          "description": "Send an EB TC using the shared EB interface when available.",
          "kind": "function"
        },
        {
          "name": "render_sci_plotly_figures",
          "line": 4601,
          "description": "Build interactive SCI figures for EB packets or accumulated OB points.\n\nThe plotting module expects attribute-based packet objects. OB telemetry can\narrive as either dictionaries or decoded objects, so normalize mappings here\nand keep the widget independent of packet representation.",
          "kind": "function"
        },
        {
          "name": "create_sci_navigation_state",
          "line": 4621,
          "description": "Create backend-owned SCI navigation state for packet/point swiping.",
          "kind": "function"
        },
        {
          "name": "sci_add_packet",
          "line": 4632,
          "description": "Normalize, dedupe, and insert an SCI packet into backend state.",
          "kind": "function"
        },
        {
          "name": "sci_current_packet",
          "line": 4682,
          "description": "",
          "kind": "function"
        },
        {
          "name": "sci_set_packet_index",
          "line": 4690,
          "description": "",
          "kind": "function"
        },
        {
          "name": "sci_set_point_index",
          "line": 4701,
          "description": "",
          "kind": "function"
        },
        {
          "name": "sci_shift_packet_index",
          "line": 4714,
          "description": "",
          "kind": "function"
        },
        {
          "name": "sci_shift_point_index",
          "line": 4719,
          "description": "",
          "kind": "function"
        }
      ],
      "classes": [
        {
          "name": "ScriptAbortRequested",
          "line": 2995,
          "description": "Raised when a script wait is interrupted by the Stop control.",
          "bases": [
            "Exception"
          ],
          "methods": []
        },
        {
          "name": "ProgressNotifier",
          "line": 3030,
          "description": "A spinner notification that can be updated/dismissed from any thread.\n\nCreation and updates are marshalled onto the NiceGUI event loop via\n``call_soon_threadsafe``, so this is safe to use from script worker threads.",
          "bases": [],
          "methods": [
            {
              "name": "__init__",
              "line": 3037,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_run_on_clients",
              "line": 3041,
              "description": "",
              "kind": "method"
            },
            {
              "name": "_create",
              "line": 3056,
              "description": "",
              "kind": "method"
            },
            {
              "name": "update",
              "line": 3068,
              "description": "Update the progress text on all open spinner notifications.",
              "kind": "method"
            },
            {
              "name": "finish",
              "line": 3079,
              "description": "Dismiss the spinner notifications.",
              "kind": "method"
            }
          ]
        }
      ]
    }
  ]
};
